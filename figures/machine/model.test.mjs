import assert from "node:assert/strict";
import test from "node:test";
import * as M from "./model.mjs";

const ALL = [true, false].flatMap((gate) => [true, false].map((key) => ({ gate, key })));

test("with both controls there is one refund and one held call", () => {
  const { totals } = M.simulate();
  assert.deepEqual([totals.effects, totals.held, totals.duplicates, totals.unapproved], [1, 1, 0, 0]);
  assert.match(M.verdict(totals), /^Safe run/);
});

test("without the key the refund happens twice", () => {
  const { totals } = M.simulate({ key: false });
  assert.deepEqual([totals.effects, totals.duplicates], [2, 1]);
  assert.match(M.verdict(totals), /refunded 2 times/);
});

test("without the gate the account is closed", () => {
  const { totals } = M.simulate({ gate: false });
  assert.deepEqual([totals.held, totals.unapproved], [0, 1]);
});

test("with neither control there are three effects", () => {
  assert.equal(M.simulate({ gate: false, key: false }).totals.effects, 3);
});

test("every run is deterministic, its clock never goes back, and its URL round-trips", () => {
  for (const config of ALL) {
    const run = M.simulate(config);
    assert.deepEqual(M.simulate(config), run);
    assert.ok(run.events.every((e, i) => e.index === i && (i === 0 || e.clock >= run.events[i - 1].clock)));
    assert.deepEqual(M.decode("?" + M.encode(config)), config);
  }
});
