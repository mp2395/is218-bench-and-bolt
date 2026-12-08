# Bench & Bolt — Reviews 2–4 Checks

## Review 2 — First Working Slice

I left the Problem field blank. The app showed “Problem must contain 1–240 characters.” I opened the queue and saw “No inquiries yet,” which showed the invalid request stayed out of the queue.

I then entered TEST-001, city, Brake rubbing, and Monday. The app saved inquiry #1 and displayed it in the queue as Pending review. The automated save-and-restart test also checks that a valid request remains in the queue with the same ID and status. Ana reopened the app and confirmed that inquiry #1 was still in the queue as Pending review.

## Review 3 — Integrated Build

I tried changing inquiry #1 directly from Pending review to Completed. The app rejected the change, and the queue still showed Pending review.

I then changed inquiry #1 to Accepted. The app displayed the repair details and instructed the coordinator to hand the summary to the repair team. I exited and reopened the app. Inquiry #1 still showed Accepted with the same repair details and handoff instructions. Monday appeared as a preference only.

## Review 4 — Improve and Hand Off

I added a “Repair team handoff” heading above the accepted inquiry details. I reopened inquiry #1 and confirmed the heading appeared above the correct record. All 7 automated tests passed after the change.Ana reopened an accepted inquiry and confirmed that the “Repair team handoff” heading made the summary easy to identify.

- [Classmate walkthrough issue and comments](https://github.com/mp2395/is218-bench-and-bolt/issues/3)
- [Handoff heading fix](https://github.com/mp2395/is218-bench-and-bolt/commit/8c9c591ce709dc8f288cba78abff121923d7e919)
- [App setup and review sections](README.md)
- [Automated tests](test_main.py)
