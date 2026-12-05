#!/usr/bin/env python3
"""Run Django checks and verify security settings are properly configured."""

import os
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

def main():
    import django
    django.setup()

    from django.core.management import call_command
    from django.conf import settings

    # Check 1: Verify SECRET_KEY has no default fallback
    print("=== Check 1: SECRET_KEY production setting ===")
    from config.settings.production import SECRET_KEY
    default_val = 'django-insecure-change-this-in-production'
    if SECRET_KEY == default_val:
        print("❌ FAIL: SECRET_KEY still has production default fallback")
        return 1
    else:
        print(f"✅ PASS: SECRET_KEY is properly set (length={len(SECRET_KEY)})")

    # Check 2: Verify throttle settings exist
    print("\n=== Check 2: REST_FRAMEWORK throttle settings ===")
    throttle_classes = settings.REST_FRAMEWORK.get('DEFAULT_THROTTLE_CLASSES', [])
    throttle_rates = settings.REST_FRAMEWORK.get('DEFAULT_THROTTLE_RATES', [])
    print(f"  DEFAULT_THROTTLE_CLASSES: {throttle_classes}")
    print(f"  DEFAULT_THROTTLE_RATES: {throttle_rates}")
    if not throttle_classes:
        print("⚠️  NOTE: No default throttle classes configured")
    if not throttle_rates:
        print("⚠️  NOTE: No default throttle rates configured")

    # Check 3: Check AUTH_PASSWORD_VALIDATORS completeness
    print("\n=== Check 3: Password validators in production ===")
    validators = settings.AUTH_PASSWORD_VALIDATORS
    names = [v['NAME'] for v in validators]
    required = [
        'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
        'django.contrib.auth.password_validation.MinimumLengthValidator',
        'django.contrib.auth.password_validation.CommonPasswordValidator',
        'django.contrib.auth.password_validation.NumericPasswordValidator',
    ]
    for r in required:
        if r in names:
            print(f"  ✅ {r}")
        else:
            print(f"  ⚠️  Missing: {r}")

    # Check 4: Verify Allauth settings
    print("\n=== Check 4: Allauth authentication settings ===")
    print(f"  ACCOUNT_AUTHENTICATION_METHOD: {settings.ACCOUNT_AUTHENTICATION_METHOD}")
    print(f"  ACCOUNT_EMAIL_REQUIRED: {settings.ACCOUNT_EMAIL_REQUIRED}")
    print(f"  ACCOUNT_EMAIL_VERIFICATION: {settings.ACCOUNT_EMAIL_VERIFICATION}")
    print(f"  ACCOUNT_USERNAME_REQUIRED: {settings.ACCOUNT_USERNAME_REQUIRED}")

    # Check 5: Verify CORS and CSRF settings
    print("\n=== Check 5: CORS & CSRF settings ===")
    print(f"  CORS_ALLOWED_ORIGINS: {settings.CORS_ALLOWED_ORIGINS}")
    print(f"  CORS_ALLOW_CREDENTIALS: {settings.CORS_ALLOW_CREDENTIALS}")
    print(f"  CSRF_TRUSTED_ORIGINS: {settings.CSRF_TRUSTED_ORIGINS}")

    # Check 6: Verify middleware order
    print("\n=== Check 6: Middleware order ===")
    middleware = settings.MIDDLEWARE
    for i, m in enumerate(middleware):
        print(f"  {i+1}. {m}")

    # Run django checks
    print("\n=== Running django check ===")
    from django.core.management import call_command
    try:
        output = call_command('check', verbosity=2)
        print(output)
    except Exception as e:
        print(f"Check failed: {e}")

    return 0

if __name__ == '__main__':
    sys.exit(main())
