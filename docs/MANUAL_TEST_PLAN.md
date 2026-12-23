# BookTrack manual verification plan

Use the local classroom/demo environment and disposable test records only. Back up any existing database before destructive testing. Record actual observed results and evidence before marking a case Pass or Fail.

| ID | Test | Steps and expected result | Actual result |
|---|---|---|---|
| F01 | Registration | Create a unique test account; account created and login available. | Not run |
| F02 | Login | Use correct credentials; reader dashboard opens. | Not run |
| F03 | Invalid login | Use wrong password; error displayed and no authenticated session. | Not run |
| F04 | Duplicate registration | Register an existing email; request rejected. | Not run |
| F05 | Logout | Log out; protected page requires login. | Not run |
| F06 | Browse catalogue | Open books as reader; available titles displayed. | Not run |
| F07 | Search/filter | Search known title; filter by genre; matching books displayed. | Not run |
| F08 | Book creation | Admin adds disposable title; catalogue contains it. | Not run |
| F09 | Book update | Admin edits disposable title; updated details persist after refresh. | Not run |
| F10 | Book deletion | Admin removes disposable title; it disappears from catalogue. | Not run |
| F11 | Reading record | Add an existing book with 0 pages; Not started shown. | Not run |
| F12 | Progress update | Change pages to an intermediate value and then total; status and percentage update. | Not run |
| F13 | Invalid pages | Try exceeding the total; validation error and prior value retained. | Not run |
| F14 | Delete reading record | Delete own disposable record; it disappears. | Not run |
| F15 | Create club | Create a unique club; creator is automatically a member. | Not run |
| F16 | Join/leave | Join another demo club, then leave; membership changes. | Not run |
| F17 | Club update/delete | Creator edits and deletes own disposable club; changes persist. | Not run |
| F18 | Admin restriction | As reader, try admin page and protected admin API; access denied. | Not run |
| F19 | Persistence | Save a reading change, restart Flask, sign in and verify the saved value. | Not run |

## Unit tests

Run `python -m pytest -q` in the backend environment. Save the actual output with a date and tester name. The existing developer notes describe prior checks but are not evidence of this new manual run.

## Defect log

Record each observed issue only; if none are found after testing, say so and identify the test run.

| ID | Related test | Description | Severity | Fix status | Retest evidence |
|---|---|---|---|---|---|
| | | | | | |

Do not mark unexecuted tests as passed.
