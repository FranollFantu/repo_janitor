## What does this PR do? 
Reworks the time-series graph to display non-idle vehicles over time, renaming the graph from `Demand Overview` to `Active Vehicles` and updating its description. Additionally, an endpoint is created to calculate non-idle vehicles datapoints and reuse caching behaviors.

## Related Work Items 
- #77308

## Screenshots/ Demos 
- A screenshot of the updated graph displaying non-idle vehicles over time.

## How to Test (Required) 
1. Validate the graph is renamed to `Active Vehicles`.
2. Confirm the graph description is updated to `View non-idle vehicles to understand usage over time.`.
3. Test the new endpoint is correctly calculating non-idle vehicles datapoints.
4. Verify caching behaviors are reused.

## Additional Notes 
- Potential risk of data inconsistencies if cache is not properly updated.
- Rollback: revert changes to the graph and endpoint, and update the cache.

## Checklist
Please ensure all checks have been filled before creating this Pull-Request. You can save this Pull-Request as a draft while correcting any mistakes. 

- [ ] The correct target branch is selected (a "develop" branch, not "main")
- [ ] The PR is named using the format: "[task#] Description"
- [ ] There are no merge conflicts
- [ ] There are two required reviewers: One FTE, One Student
- [ ] There are proper uses of documentation and comments
- [ ] The requirements.txt and package.json have been updated with any new dependencies
- [ ] Any added files/directories follow the Repository Hygiene Standard
- [ ] ADO task(s) corresponding to this PR are attached
- [ ] Unrelated task(s) are not attached to this PR
- [ ] After the PR review, this branch will be merged using "squash-commit"