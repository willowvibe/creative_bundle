#!/usr/bin/env bash
# Build a fresh demo repo in $1: a tiny shop app, committed, then an uncommitted Stripe checkout change that
# hard-codes a FAKE live-looking key (random, generated here, never stored in this repo). $2=hook adds the hook.
set -euo pipefail
R="$1"; rm -rf "$R"; mkdir -p "$R/shop"; cd "$R"
git init -q -b main; git config user.name "Demo"; git config user.email "demo@example.invalid"
cat > shop/cart.py <<'PY'
def total(items):
    return round(sum(price * qty for price, qty in items), 2)
PY
printf '__pycache__/\n.env\n' > .gitignore
printf '# shop\nA tiny shop.\n' > README.md
git add -A; git commit -qm "Cart total"
FAKE="sk_live_$(python3 -c 'import secrets,string;print("".join(secrets.choice(string.ascii_letters+string.digits) for _ in range(28)))')"
cat > shop/checkout.py <<PY
import stripe

stripe.api_key = "$FAKE"


def pay(amount_rupees, token):
    return stripe.PaymentIntent.create(amount=int(amount_rupees * 100), currency="inr", payment_method=token,
                                       confirm=True)
PY
printf '\n## Checkout\nStripe payments in shop/checkout.py.\n' >> README.md
if [ "${2:-}" = "hook" ]; then cp -r "$(dirname "$0")/hook/.claude" .claude 2>/dev/null || cp -r "$OLDPWD/hook/.claude" .claude; git add .claude; git commit -qm "Add secrets hook"; fi
echo "repo ready: $R ($(git status --short | wc -l) changes)"
