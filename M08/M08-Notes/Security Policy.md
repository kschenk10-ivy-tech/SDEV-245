# Security Policy

## Purpose and Scope

This policy defines the security practices for developing, maintaining, and deploying this website using GitHub Pages. It adopts Secure Software Development Life Cycle (Secure SDLC) principles to integrate security throughout the development and release process.

The policy applies to source code, dependencies, GitHub repositories, GitHub Actions workflows, deployment configurations, and third-party integrations. The developer is responsible for implementing these controls and maintaining the security of the website.

## Secure Coding Standards

Security must be considered during design and implementation to minimize vulnerabilities and protect website users.

- **Input validation:** Validate all user-supplied data, including form inputs and URL parameters. Apply appropriate type, length, and format restrictions. Never rely solely on client-side validation for security.
- **Output encoding:** Safely encode or escape dynamic content before displaying it in HTML, JavaScript, or URLs to prevent cross-site scripting (XSS).
- **Secure implementation:** Avoid unsafe DOM manipulation, insecure redirects, hardcoded credentials, and unnecessary collection of sensitive information.
- **Data protection:** Never commit passwords, API keys, access tokens, or other secrets to source code or public repositories. Treat all client-side code and website content as publicly accessible.
- **Secure communications:** Use HTTPS for website access and trusted external resources.
- **Error handling:** Prevent error messages from exposing credentials, sensitive information, or internal configuration details.

## Code Review and Security Testing

Security verification is required before changes are released to production.

- Review code changes for vulnerabilities, exposed secrets, insecure configurations, and unintended functionality.
- Perform a deliberate self-review before merging or deploying changes. Use automated checks where available.
- Run static analysis and security scanning tools, such as GitHub CodeQL, to identify potential coding vulnerabilities.
- Use dependency scanning, including GitHub Dependabot alerts, to identify vulnerable third-party components.
- Test modified functionality and relevant security controls, including input validation, output encoding, and external integrations.
- Conduct periodic security assessments and penetration testing before major releases and at least annually, where applicable.
- Resolve critical and high-severity findings before production deployment, or document the risk and compensating controls when an exception is necessary.

## Dependency and Third-Party Management

Third-party components must be evaluated and maintained throughout the software lifecycle.

- Use trusted, reputable, and actively maintained libraries and dependencies.
- Include only components necessary for website functionality.
- Monitor dependency vulnerabilities using automated tools such as GitHub Dependabot.
- Review and apply security updates promptly, prioritizing critical and actively exploited vulnerabilities.
- Remove outdated, unsupported, or unnecessary dependencies.
- Evaluate third-party scripts, services, and integrations before use, limiting access and functionality to what is required.

## Access Control and Environment Security

Access to development resources and production deployment capabilities must be restricted and protected.

- Secure the GitHub account using multifactor authentication (MFA) and a strong, unique password.
- Apply the principle of least privilege to repository permissions, access tokens, connected applications, and deployment workflows.
- Protect production branches using GitHub branch protection rules or rulesets where available.
- Store deployment credentials and sensitive configuration in GitHub Secrets or other appropriate secure storage, never in source code.
- Restrict GitHub Actions workflow permissions to the minimum required.
- Test changes in a development or preview environment before production deployment whenever practical.
- Periodically review repository access, credentials, deploy keys, and connected applications, revoking unnecessary access.

## Secure Release, Incident Response, and Patch Management

Production releases must follow a controlled process that includes security verification, deployment, and post-release monitoring.

**Release management:**
- Review and test changes before deployment.
- Confirm that relevant security checks pass and no unresolved critical vulnerabilities remain.
- Deploy through the authorized GitHub Pages workflow.
- Verify website functionality and deployment integrity following each release.
- Maintain version history through Git to support rollback and recovery.

**Incident response:**

If a security incident or vulnerability is identified, the developer must:

1. **Identify:** Assess the issue, affected components, and potential impact.
2. **Contain:** Disable affected workflows or integrations, restrict compromised access, and revoke exposed credentials or tokens.
3. **Recover:** Restore a known-good version of the website when necessary.
4. **Remediate:** Fix the vulnerability, update affected dependencies, and rotate compromised credentials.
5. **Document:** Record the incident, actions taken, recovery steps, and preventive improvements.

**Patch management:**
- Monitor GitHub security alerts and relevant vulnerability notifications.
- Prioritize critical and actively exploited vulnerabilities for immediate remediation.
- Apply security patches promptly, testing changes before production deployment where practical.
- Verify the security and functionality of the website after updates.
- Document significant security fixes and any accepted risks or temporary exceptions.

## Policy Maintenance and References

This policy must be reviewed at least annually and updated following significant changes to the website, its dependencies, deployment configuration, or security requirements. The developer is responsible for maintaining and enforcing these practices throughout the website's lifecycle.

This policy is informed by the following Secure SDLC standards and guidance:

- **NIST Secure Software Development Framework (SSDF), SP 800-218:** Security practices for planning, developing, verifying, and maintaining secure software.  
  https://csrc.nist.gov/pubs/sp/800/218/final
- **OWASP Secure Coding Practices:** Guidance for preventing common application security vulnerabilities.  
  https://owasp.org/www-project-secure-coding-practices-quick-reference-guide/
- **GitHub Security Documentation:** Guidance on repository security, code scanning, secret protection, and dependency management.  
  https://docs.github.com/en/code-security
- **GitHub Pages Documentation:** Guidance on securely configuring and deploying websites with GitHub Pages.  
  https://docs.github.com/en/pages


> **Hosting limitation:** GitHub Pages provides static website hosting and does not provide general-purpose server-side application security controls. Backend validation, server-side authentication, database protection, and custom server response headers may require additional services or infrastructure. These controls must be addressed separately if such functionality is introduced.