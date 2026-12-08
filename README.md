# Bench & Bolt — Group Customer Studio

Independent working draft based on the Megha Patel and Ana Sanchez [team plan](SPEC.md). Review with the team before choosing the version to publish. The app is a local Python terminal program for a fictional bike shop. It uses synthetic labels and a JSON queue.

## Setup

Run from this folder with Python 3.10 or newer. No extra packages are needed.

```bash
python3 main.py
python3 -m unittest -v
```

The app saves to `data/inquiries.json`. To rehearse with a separate queue, run `python3 main.py --data ./data/demo.json`. Record the ID displayed when you save.

## First Working Slice

Choose **1. Add inquiry**. Enter `TEST-001`, `city`, `Brake rubbing`, and `Monday`. Choose **2. View queue** and find the saved ID under **Pending review**. Try another entry with a blank problem. It should be rejected. Exit, reopen the app with the same command, and find the original entry again.

A small validation function cleans and checks intake fields before the app writes to disk. Tested results and source are in [CHECKS.md](CHECKS.md), [main.py](main.py), and [test_main.py](test_main.py). Team and classmate observations are pending.

## Integrated Build

Try option **4** on that request, enter its ID, and enter **Completed**. The app rejects the jump from Pending review. Repeat with **Accepted**. The summary shows who needs the repair, the problem, and the preferred day. The coordinator can use this summary to hand off the request in person. Reopen the app and confirm the status in the queue. Complete the accepted inquiry only after the demo handoff.

Allowed transitions live in one dictionary. Review the [customer notes](customer-kit/CUSTOMER-NOTES.md) for the simulated scope agreement. The bounded simulated change and teammate check are pending. See [tests and evidence](CHECKS.md).

## Improve and Hand Off

Give a classmate the setup steps above and ask them to save a request, reopen the program, reject a direct move to Completed, accept the request, and read the repair summary. Watch without coaching and then switch roles. Log the actual observation, a useful change, and the retry in an issue and link it here. The simulated customer acceptance and actual teammate contributions are pending. See [test source](test_main.py) and [checks](CHECKS.md).

For your live demo, use a fresh synthetic queue and show one inquiry from intake to Accepted. Explain that the preferred day is a preference. Point to the test that verifies the forbidden transition leaves the saved file unchanged. Each teammate should show a change they actually made or reviewed.
