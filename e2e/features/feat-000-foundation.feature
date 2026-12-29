@FEAT-000
Feature: FEAT-000 Foundation
  The foundation preview, shell, formatting, and invitation linking behavior is verifiable in business terms.

  @FEAT-000 @FAC-001
  Scenario: Preview reports backend health when the service is reachable
    Given the preview service is running with the backend available
    When the React preview asks the same origin for backend health
    Then the preview shows the service as reachable
    And the health result is not shown as unavailable

  @FEAT-000 @FAC-001
  Scenario: Preview shows a safe unavailable state when the backend cannot answer
    Given the preview service is running with the backend unavailable
    When the React preview asks the same origin for backend health
    Then the preview shows a sanitized unavailable state
    And the preview does not show a false ready result

  @FEAT-000 @FAC-002
  Scenario: Released authenticated surface shows its shell and dismisses the shared dialog frame
    Given an authenticated manager has a released management surface
    When the manager opens the class schedule shell
    Then the shell navigation shows the released management options
    When the manager opens the Publish class dialog
    And the manager closes the dialog with the × Close dialog control
    Then the publish action is not invoked
    When the manager opens the Publish class dialog again
    And the manager closes the dialog with Cancel
    Then the publish action is not invoked

  @FEAT-000 @FAC-002
  Scenario: Published date and period formats match the foundation examples
    Given the foundation format examples are frozen
    When the date, date-time, and quarter outputs are rendered
    Then each output matches the published foundation example

  @FEAT-000 @FAC-003
  Scenario: A verified unused invitation links only the intended member once
    Given a verified unused invitation exists for one imported member
    When the API receives an acceptance request from the matching member identity
    Then the API response reports the intended imported member as linked
    And the response does not link any other imported member
    When the API receives another acceptance request for the same invitation
    Then the API response rejects the invitation as already consumed
    And the original member link remains unchanged in the response state

  @FEAT-000 @FAC-003
  Scenario: Ambiguous invitation acceptance requires staff verification
    Given two imported members share the same verified address
    When the API receives an acceptance request from a matching member identity
    Then the API response requires staff verification
    And the response does not automatically link any imported member
