Feature: User Authentication
  As a FYPilot user
  I want to sign in with valid university credentials
  So that I can access my role-specific dashboard

  Scenario: Successful student login creates an active session
    Given a clean authentication service
    When I log in with email "l226543@lhr.nu.edu.pk", password "password123", and role "student"
    Then a session is created for role "student"
    And the redirect route is "dashboard.html"

  Scenario: Login fails with non-university email
    Given a clean authentication service
    When I attempt to log in with email "user@gmail.com", password "password123", and role "student"
    Then login fails with an InvalidCredentialsError

  Scenario: Login fails with short password
    Given a clean authentication service
    When I attempt to log in with email "l226543@lhr.nu.edu.pk", password "short", and role "student"
    Then login fails with an InvalidCredentialsError
