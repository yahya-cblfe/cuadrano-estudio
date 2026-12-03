#!/usr/bin/env bash
# Smoke tests for the contact Worker. Run `npx wrangler dev --port 8787` first (no key needed),
# then: BASE=http://127.0.0.1:8787 bash test/smoke.sh
# Without RESEND_API_KEY a valid submission returns 503 not_configured, i.e. nothing is sent.
set -u
BASE="${BASE:-http://127.0.0.1:8787}"
O="https://estudio.cuadrano.com"
pass=0; fail=0
check() { # name expected_status actual_status body [must_contain]
  if [[ "$3" == "$2" && ( -z "${5:-}" || "$4" == *"$5"* ) ]]; then echo "PASS  $1 → $3 $4"; pass=$((pass+1));
  else echo "FAIL  $1 → got $3 $4 (want $2 ${5:-})"; fail=$((fail+1)); fi
}
post() { # ip origin body [content-type]
  curl -s -o /tmp/smoke.body -w '%{http_code}' -X POST "$BASE/contact" \
    -H "CF-Connecting-IP: $1" -H "Origin: $2" -H "Accept: application/json" \
    -H "Content-Type: ${4:-application/json}" --data-binary "$3"
}
VALID='{"nombre":"Prueba","negocio":"Bar Prueba","tipo":"Restaurante","contacto":"prueba@example.com","interes":["Reservas y citas"],"mensaje":"hola\nque tal","lang":"es","consent":true}'

s=$(curl -s -o /tmp/smoke.body -w '%{http_code}' -X OPTIONS "$BASE/contact" -H "Origin: $O" -H 'Access-Control-Request-Method: POST' -D /tmp/smoke.hdr)
check "preflight allowed origin" 204 "$s" "$(grep -i '^access-control-allow-origin' /tmp/smoke.hdr | tr -d '\r')" "$O"
s=$(curl -s -o /dev/null -w '%{http_code}' -X OPTIONS "$BASE/contact" -H 'Origin: https://evil.example')
check "preflight other origin" 403 "$s" ""
s=$(post 10.0.0.1 https://evil.example "$VALID"); check "POST other origin" 403 "$s" "$(cat /tmp/smoke.body)" origin
s=$(curl -s -o /tmp/smoke.body -w '%{http_code}' "$BASE/contact" -H "Origin: $O"); check "GET" 405 "$s" "$(cat /tmp/smoke.body)"
s=$(curl -s -o /tmp/smoke.body -w '%{http_code}' "$BASE/" -H "Origin: $O"); check "other path" 404 "$s" "$(cat /tmp/smoke.body)"
s=$(post 10.0.0.2 $O '{"nombre":"","negocio":"X","contacto":"hola"}'); check "missing name + bad contact" 400 "$s" "$(cat /tmp/smoke.body)" '"fields":["nombre","contacto","consent"]'
s=$(post 10.0.0.2 $O '{"nombre":"A","negocio":"X","contacto":"123"}'); check "too-short phone" 400 "$s" "$(cat /tmp/smoke.body)" contacto
s=$(post 10.0.0.2 $O "{\"nombre\":\"A\",\"negocio\":\"X\",\"contacto\":\"a@b.es\",\"mensaje\":\"$(printf 'x%.0s' {1..3100})\"}"); check "message too long" 400 "$s" "$(cat /tmp/smoke.body)" mensaje
s=$(post 10.0.0.2 $O 'not json'); check "malformed JSON" 400 "$s" "$(cat /tmp/smoke.body)" bad_body
s=$(post 10.0.0.2 $O 'nombre=a' text/plain); check "unsupported content type" 400 "$s" "$(cat /tmp/smoke.body)" bad_body
s=$(post 10.0.0.3 $O '{"nombre":"Bot","negocio":"Bot","contacto":"bot@example.com","web":"http://spam.example"}'); check "honeypot → fake ok, no send" 200 "$s" "$(cat /tmp/smoke.body)" '"ok":true'
s=$(post 10.0.0.4 $O '{"nombre":"A","negocio":"X","contacto":"a@b.es"}'); check "no consent → invalid" 400 "$s" "$(cat /tmp/smoke.body)" '"fields":["consent"]'
s=$(post 10.0.0.4 $O "$VALID"); check "valid email, no key → not sent" 503 "$s" "$(cat /tmp/smoke.body)" not_configured
s=$(post 10.0.0.4 $O '{"nombre":"Prova","negocio":"Celler","contacto":"+34 600 00 00 00","lang":"ca","consent":true}'); check "valid phone, no key → not sent" 503 "$s" "$(cat /tmp/smoke.body)" not_configured
# no-JS form post → 303 back to the page
s=$(curl -s -o /dev/null -w '%{http_code} %{redirect_url}' -X POST "$BASE/contact" -H "CF-Connecting-IP: 10.0.0.5" -H "Origin: $O" \
  --data-urlencode nombre=Prova --data-urlencode negocio=Hotel --data-urlencode contacto=a@b.cat --data-urlencode interes=A --data-urlencode interes=B --data-urlencode privacidad=1 --data-urlencode lang=ca)
check "no-JS form post redirects (ca)" "303 $O/ca/#form-error" "$s" ""
s=$(curl -s -o /dev/null -w '%{http_code} %{redirect_url}' -X POST "$BASE/contact" -H "CF-Connecting-IP: 10.0.0.6" -H "Origin: $O" --data-urlencode nombre= --data-urlencode lang=en)
check "no-JS form post redirects (en)" "303 $O/en/#form-invalid" "$s" ""
s=$(curl -s -o /dev/null -w '%{http_code} %{redirect_url}' -X POST "$BASE/contact" -H "CF-Connecting-IP: 10.0.0.5" -H "Origin: $O" --data-urlencode nombre= --data-urlencode lang=es)
check "no-JS invalid redirects (es)" "303 $O/#form-invalid" "$s" ""
# rate limit: same IP, 6 valid submissions within a minute → the 6th is 429
for i in 1 2 3 4 5; do post 10.0.0.9 $O "$VALID" >/dev/null; done
s=$(post 10.0.0.9 $O "$VALID"); check "rate limit 6th request" 429 "$s" "$(cat /tmp/smoke.body)" rate_limited
s=$(post 10.0.0.10 $O "$VALID"); check "other IP not limited" 503 "$s" "$(cat /tmp/smoke.body)" not_configured
echo "---- $pass passed, $fail failed"
[[ $fail == 0 ]]
