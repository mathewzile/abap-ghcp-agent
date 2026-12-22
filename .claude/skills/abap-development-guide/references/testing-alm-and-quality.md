# Testing, ALM, and Quality

## Source scope

Based on Software Testing with ABAP Unit, pp. 108-142, and Application Lifecycle Management, pp. 174-196.

## ABAP Unit

- Apply the guide's iterative quality mindset: Code - Test - Repeat (pp. 141-142).
- Plan unit tests during technical design. Tailor scope to the system, risk and lifecycle. [DSAG recommendations, 4ce9e5e](https://github.com/1DSAG/ABAP-Leitfaden/blob/4ce9e5ed757c0b2b9eee60bf893d891c9b994618/docs/testing/recommendations.md) present test-driven development as an option, not a universal requirement.
- Add or update focused tests for changed business logic. Follow [Clean ABAP Unit](../../clean-abap/references/abap-unit.md) for placement, dependency isolation and assertions.

Project rule for new or changed ABAP class behavior: work test-first, one vertical slice at a time.

1. Use the public interfaces agreed in the architect handoff. Otherwise propose each test boundary with a one-line explanation of what it catches and confirm before writing tests.
2. Write one ABAP Unit test and run it to confirm it fails for the expected reason.
3. Implement only enough to pass, rerun the test, then repeat for the next slice.

## ALM and quality

- Use continuous developer self-review, peer code review, and quality gates in the release process (pp. 176-183).
- Configure automated checks for developer/background runs and transport-release online checks. Use code pal for ABAP, code pal for ABAP Cloud (`/CC4A/CODE_PAL`), abapOpenChecks, and S/4HANA readiness checks where applicable.
- Keep changes traceable and align development, testing, approval, and deployment with the team's ALM process. Apply the team's documented version-control and deployment recommendation.

## Review questions

- What behavior changed, and which test protects it?
- Has the change passed local checks and the project's quality gates?
- Is the change traceable to a requirement, defect, or transport?
- Are deployment and rollback impacts understood?
- Are version-control and review records sufficient for future maintenance?
