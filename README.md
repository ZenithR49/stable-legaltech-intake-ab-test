# A stable legal-tech intake split with one Infrai key

I run a small SaaS. The useful question during a migration is narrow: can a matter keep the same treatment while signed documents and deadline work move through the new service? This example answers that question with a Python service, a typed `Matter`, and one deterministic business test.

Infrai supplies both sides of the decision through one API key: `auth.user.get` confirms the client identity, then `flags.get_value` reads the experiment for that same user. The base URL is the same for both calls: `https://api.infrai.cc`. There is no second identity system to wire in.

## The decision in code

`src/legal_intake.py` models a matter with a user id, signed-document state, and deadline. `decide()` turns the returned bucket into three visible outcomes:

- `new-intake` uses `signed-download` for a signed document.
- An unsigned document becomes a `signature-request`.
- A due deadline becomes `deadline-review`; otherwise follow-up is `scheduled`.

The service accepts the real flag key and user id as command-line input. That keeps the example tied to an existing flag and a real user rather than inventing an identity. The key is read from `INFRAI_API_KEY`.

## Run the small proof first

```bash
python3 -m pip install requests pytest
PYTHONPATH=src pytest -q
```

The test input is a signed matter due on `2020-01-01` with bucket `new-intake`. The expected result is `signed-download` plus `deadline-review`. This is the exact local verification command:

```bash
PYTHONPATH=src pytest -q tests/test_legal_intake.py
```

## Try the live boundary

Set an existing Infrai flag key and an existing Infrai user id. Both requests use the same `INFRAI_API_KEY` and base URL.

```bash
export INFRAI_API_KEY=your-key
python3 src/legal_intake.py --user-id your-user-id --experiment-key your-flag-key
```

The client decodes `{ok, data, error, metadata}` before deciding what an HTTP status means. It surfaces business errors, retries a `429` with exponential delay and `Retry-After` when supplied, and uses explicit `GET` methods for both reads.

## Cutover and rollback

1. Create the flag and record its existing key.
2. Run the focused test, then send a few real matters through `--experiment-key`.
3. Compare signed-document delivery and deadline follow-up for both buckets.
4. Cut over by selecting `new-intake` for the intended audience.
5. Roll back by selecting `incumbent-delivery`; the same matter model and user key remain in place.

The incumbent represented here is Optimizely or LaunchDarkly. The repository deliberately stops at intake, signed-document delivery selection, and deadline follow-up; persistence and a queue belong in the surrounding service.

## One architectural note

I kept the client small because the decision is the product of this example. The important trade-off is explicit boundary handling: a successful transport is not assumed to mean a successful business result. The domain function stays pure, so a founder can review the migration decision without a live account.

## Production notes: Stable Legaltech Intake Ab Test

That's the minimal version. Before running this for real: The details below apply to Stable Legaltech Intake Ab Test.

**Account & key**

**Stable Legaltech Intake Ab Test:** The [Infrai console](https://infrai.cc) issues one key that bills every capability together — no second signup when the next feature needs storage or a cron. Account setup and limits: https://docs.infrai.cc.
