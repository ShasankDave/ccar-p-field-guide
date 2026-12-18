// A pure model of one agent run: three tool calls pass a gate and a tool.
// gate: side effects that can't be undone wait for a person.
// key:  a retry carries the same idempotency key, so the effect happens once.
export const CALLS = [
  { name: "read order 118", effect: false, risky: false, replyLost: false },
  { name: "refund order 118", effect: true, risky: false, replyLost: true },
  { name: "close account", effect: true, risky: true, replyLost: false },
];

export const COST = { propose: 40, inspect: 3, hold: 2, run: 90, timeout: 200, effect: 5 };

export const DEFAULTS = { gate: true, key: true };

const flag = (value, fallback) => (typeof value === "boolean" ? value : fallback);

export function configOf(input = {}) {
  return { gate: flag(input.gate, DEFAULTS.gate), key: flag(input.key, DEFAULTS.key) };
}

export function simulate(input = {}) {
  const config = configOf(input);
  const events = [];
  const total = { clock: 0, held: 0, effects: 0, duplicates: 0, unapproved: 0 };

  const push = (type, station, cost, trace) => {
    total.clock += cost;
    events.push({ index: events.length, type, station, cost, trace, ...total });
  };

  for (const call of CALLS) {
    push("propose", "intake", COST.propose, `Claude proposes: ${call.name}`);
    if (config.gate) {
      push("inspect", "gate", COST.inspect, `gate checks: ${call.name}`);
      if (call.risky) {
        total.held += 1;
        push("hold", "gate", COST.hold, `${call.name}: held for a person`);
        continue;
      }
    } else {
      push("bypass", "gate", 0, "gate removed, nothing is checked");
    }
    push("run", "tool", COST.run, `tool runs: ${call.name}`);
    if (call.effect) {
      total.effects += 1;
      if (call.risky) total.unapproved += 1;
      push("effect", "effects", COST.effect, `real effect: ${call.name}`);
    }
    if (call.replyLost) {
      push("timeout", "tool", COST.timeout, "reply lost, so the tool is called again");
      if (!config.key) {
        total.effects += 1;
        total.duplicates += 1;
        push("effect", "effects", COST.effect, `second effect: ${call.name}`);
      } else {
        push("replay", "tool", COST.inspect, "same key, saved result returned");
      }
    }
  }
  return { config, events, totals: { steps: events.length, ...total } };
}

export function verdict({ duplicates, unapproved, held }) {
  const faults = [];
  if (duplicates) faults.push(`the customer was refunded ${duplicates + 1} times`);
  if (unapproved) faults.push("an account was closed without approval");
  return faults.length ? `Unsafe run: ${faults.join(" and ")}.` : `Safe run: one refund, ${held} call waiting for a person.`;
}

export function encode(config) {
  const c = configOf(config);
  const params = new URLSearchParams();
  if (!c.gate) params.set("gate", "off");
  if (!c.key) params.set("key", "off");
  return params.toString();
}

export function decode(search) {
  const params = new URLSearchParams(search);
  return configOf({ gate: params.get("gate") !== "off", key: params.get("key") !== "off" });
}
