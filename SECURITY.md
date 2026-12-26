# Security Policy

## Supported Versions

We actively maintain and provide security updates for the following versions of KromaBot:

| Version | Supported          | Notes |
| ------- | ------------------ | ----- |
| 1.x.x   | :white_check_mark: | Current stable release |
| < 1.0   | :x:                | No longer maintained |

## Reporting a Vulnerability

We take the security of KromaBot seriously. If you discover a security vulnerability, please follow these guidelines:

### How to Report

**Please do NOT open public GitHub issues for security vulnerabilities.**

Instead, please report security issues privately via:

- **Email**: [lucacavallaro.itdeveloper@gmail.com](mailto:lucacavallaro.itdeveloper@gmail.com)
- **Subject**: `[SECURITY] KromaBot - Brief description`

### What to Include

When reporting a vulnerability, please provide:

1. **Description**: Clear explanation of the vulnerability
2. **Impact**: Potential impact and affected components
3. **Steps to reproduce**: Detailed steps to demonstrate the issue
4. **Proof of concept**: Code, screenshots, or logs if applicable
5. **Suggested fix**: If you have ideas for remediation (optional)

### Response Timeline

- **Acknowledgment**: Within 48 hours of receipt
- **Initial assessment**: Within 7 days
- **Status updates**: Weekly until resolution
- **Resolution**: Target within 30 days for critical issues

### Disclosure Policy

- We will work with you to understand and validate the issue
- Once fixed, we will publicly disclose the vulnerability
- You will be credited in our security advisories (unless you prefer anonymity)
- We follow a 90-day disclosure deadline (can be extended if needed)

## Security Best Practices for Users

### Environment Configuration

1. **Never commit secrets**: Use `.env` files and add them to `.gitignore`
2. **Use strong tokens**: Generate secure Telegram bot tokens via BotFather
3. **Limit permissions**: Only grant necessary permissions to your bot
4. **Regular updates**: Keep dependencies updated with `pip install --upgrade -r requirements.txt`

### Deployment Security

1. **Fly.io secrets**: Use `fly secrets set` for sensitive data, never hardcode
2. **Volume permissions**: Ensure SQLite database has restricted access
3. **Network isolation**: Use Fly.io's private networking when possible
4. **Monitor logs**: Regularly check `fly logs` for suspicious activity

### Data Protection

1. **User privacy**: KromaBot only stores user preferences and extracted colors
2. **No PII collection**: We don't collect personally identifiable information
3. **Data retention**: User data is stored locally and can be deleted on request
4. **GDPR compliance**: EU users can request data deletion per GDPR Article 17

## Known Security Considerations

### Telegram Bot API

- Bot tokens grant full control over the bot - treat them as passwords
- Webhooks are more secure than polling (consider for production)
- Rate limiting is handled by Telegram's infrastructure

### Image Processing

- Malicious images could potentially exploit PIL/Pillow vulnerabilities
- We use `max_image_size` limits to prevent DoS attacks
- Images are processed in isolated memory buffers

### Dependencies

- We monitor security advisories for all dependencies
- Automated updates via Dependabot (when enabled)
- Regular `pip-audit` scans recommended

## Security Features

KromaBot includes these security measures:

✅ **Input validation**: All user inputs are sanitized and validated  
✅ **Error handling**: Detailed errors logged, user-friendly messages shown  
✅ **Resource limits**: Image size and processing time limits enforced  
✅ **No code injection**: Safe string formatting, no eval() usage  
✅ **Dependency scanning**: Regular security audits  

## Responsible Disclosure Recognition

We appreciate security researchers who help improve KromaBot's security. Contributors who report valid vulnerabilities will be:

- Credited in our SECURITY.md (with permission)
- Mentioned in release notes
- Added to our Hall of Fame (for critical findings)

## Security Updates

Subscribe to security updates:

- **GitHub releases**: Watch this repository for security patches
- **Security advisories**: Check [GitHub Security Advisories](../../security/advisories)
- **Email notifications**: Available for critical vulnerabilities

## Contact

For security-related questions:

- **Security issues**: [YOUR_SECURITY_EMAIL@example.com](mailto:YOUR_SECURITY_EMAIL@example.com)
- **General questions**: Open a GitHub Discussion
- **Urgent matters**: Use email with `[URGENT SECURITY]` in subject

---

**Last updated**: December 26, 2026  
**Policy version**: 1.0