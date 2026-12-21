const AUTH_ENABLED = false; // Set to true to re-enable Google OAuth authentication

const SESSION_COOKIE_NAME = "nuvem_docs_session";
const OAUTH_COOKIE_NAME = "nuvem_docs_oauth";
const SESSION_TTL_SECONDS = 60 * 60 * 8; // 8 horas
const OAUTH_TTL_SECONDS = 60 * 10; // 10 minutos

const GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth";
const GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token";
const GOOGLE_USERINFO_URL = "https://openidconnect.googleapis.com/v1/userinfo";

const PUBLIC_ASSETS = new Set([
  "/assets/appsmenu_bg.png",
  "/assets/wordmark_white.png",
  "/assets/favicon.png",
]);

const encoder = new TextEncoder();
const decoder = new TextDecoder();

function bytesToBase64Url(bytes) {
  let binary = "";
  for (let i = 0; i < bytes.length; i++) {
    binary += String.fromCharCode(bytes[i]);
  }
  return btoa(binary).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

function base64UrlToBytes(input) {
  const normalized = input.replace(/-/g, "+").replace(/_/g, "/");
  const padded = normalized + "=".repeat((4 - (normalized.length % 4)) % 4);
  const binary = atob(padded);
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i++) {
    bytes[i] = binary.charCodeAt(i);
  }
  return bytes;
}

function encodeJsonBase64Url(obj) {
  return bytesToBase64Url(encoder.encode(JSON.stringify(obj)));
}

function decodeJsonBase64Url(input) {
  return JSON.parse(decoder.decode(base64UrlToBytes(input)));
}

function randomBase64Url(byteLength = 32) {
  const bytes = new Uint8Array(byteLength);
  crypto.getRandomValues(bytes);
  return bytesToBase64Url(bytes);
}

async function computePkceChallenge(verifier) {
  const digest = await crypto.subtle.digest("SHA-256", encoder.encode(verifier));
  return bytesToBase64Url(new Uint8Array(digest));
}

async function importHmacKey(secret, usages) {
  return crypto.subtle.importKey(
    "raw",
    encoder.encode(secret),
    { name: "HMAC", hash: "SHA-256" },
    false,
    usages
  );
}

async function createSignedToken(data, secret, ttlSeconds) {
  const payload = {
    ...data,
    exp: Math.floor(Date.now() / 1000) + ttlSeconds,
  };
  const payloadB64 = encodeJsonBase64Url(payload);
  const key = await importHmacKey(secret, ["sign"]);
  const sig = await crypto.subtle.sign("HMAC", key, encoder.encode(payloadB64));
  return `${payloadB64}.${bytesToBase64Url(new Uint8Array(sig))}`;
}

async function verifySignedToken(token, secret) {
  if (!token || !secret || typeof token !== "string") return null;
  const parts = token.split(".");
  if (parts.length !== 2 || !parts[0] || !parts[1]) return null;

  try {
    const [payloadB64, sigB64] = parts;
    const key = await importHmacKey(secret, ["verify"]);
    const sigBytes = base64UrlToBytes(sigB64);
    const valid = await crypto.subtle.verify(
      "HMAC",
      key,
      sigBytes,
      encoder.encode(payloadB64)
    );
    if (!valid) return null;

    const payload = decodeJsonBase64Url(payloadB64);
    const now = Math.floor(Date.now() / 1000);
    if (!payload || !payload.exp || payload.exp < now) {
      return null;
    }
    return payload;
  } catch {
    return null;
  }
}

function getCookie(request, name) {
  const header = request.headers.get("Cookie") || "";
  for (const part of header.split(";")) {
    const idx = part.indexOf("=");
    if (idx === -1) continue;
    const k = part.slice(0, idx).trim();
    if (k === name) {
      const raw = part.slice(idx + 1).trim();
      try {
        return decodeURIComponent(raw);
      } catch {
        return raw;
      }
    }
  }
  return null;
}

function buildCookieHeader(name, value, maxAge, isHttps) {
  const attrs = [
    `${name}=${encodeURIComponent(value)}`,
    "Path=/",
    "HttpOnly",
    "SameSite=Lax",
    `Max-Age=${maxAge}`,
  ];
  if (isHttps) attrs.push("Secure");
  return attrs.join("; ");
}

function safeRedirect(nextPath) {
  if (!nextPath || typeof nextPath !== "string") return "/";
  if (!nextPath.startsWith("/") || nextPath.startsWith("//") || nextPath.startsWith("/\\")) {
    return "/";
  }
  if (nextPath.startsWith("/_auth/")) {
    return "/";
  }
  return nextPath;
}

function parseList(rawValue) {
  if (!rawValue || typeof rawValue !== "string") return [];
  return rawValue
    .split(/[\s,;]+/)
    .map((item) => item.trim().toLowerCase())
    .filter(Boolean);
}

function isAuthorizedUser(userinfo, env) {
  if (!userinfo || userinfo.email_verified !== true) {
    return { allowed: false, reason: "E-mail do Google não verificado." };
  }

  const email = (userinfo.email || "").trim().toLowerCase();
  const atIndex = email.lastIndexOf("@");
  if (atIndex === -1) {
    return { allowed: false, reason: "Conta Google sem endereço de e-mail válido." };
  }
  const emailDomain = email.slice(atIndex + 1);
  const hostedDomain = (userinfo.hd || "").trim().toLowerCase();

  const allowedDomains = parseList(env.ALLOWED_DOMAINS);
  const allowedEmails = new Set(parseList(env.ALLOWED_EMAILS));

  if (allowedDomains.length === 0 && allowedEmails.size === 0) {
    return {
      allowed: false,
      reason: "Acesso não configurado (defina ALLOWED_DOMAINS ou ALLOWED_EMAILS).",
    };
  }

  if (allowedEmails.has(email)) {
    return { allowed: true, email };
  }

  if (allowedDomains.includes(emailDomain)) {
    if (hostedDomain && hostedDomain !== emailDomain) {
      return {
        allowed: false,
        reason: "Domínio corporativo (hd) do Google não corresponde ao e-mail informado.",
      };
    }
    return { allowed: true, email };
  }

  return {
    allowed: false,
    reason: `A conta ${email} não tem permissão para acessar esta documentação.`,
  };
}

function escapeHtml(value) {
  return String(value || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function renderLoginPage(nextPath, errorMsg = "", status = 200) {
  const safeNext = safeRedirect(nextPath);
  const startUrl = `/_auth/start?next=${encodeURIComponent(safeNext)}`;
  const html = `<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Login — Documentação do ERP Nuvem Jr.</title>
  <link rel="icon" type="image/png" href="/assets/favicon.png" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&family=Sora:wght@600;700&display=swap" rel="stylesheet" />
  <style>
    :root {
      --nuvem-white: #FFFFFF;
      --nuvem-black: #000000;
      --nuvem-pink: #F52A95;
      --nuvem-surface-card: #181A20;
      --nuvem-border-subtle: #27272A;
      --nuvem-muted: #A1A1AA;
    }
    * { box-sizing: border-box; }
    body {
      font-family: "Poppins", system-ui, -apple-system, sans-serif;
      background-color: var(--nuvem-black);
      background-image: url("/assets/appsmenu_bg.png");
      background-size: cover;
      background-position: center;
      background-repeat: no-repeat;
      background-attachment: fixed;
      color: var(--nuvem-white);
      display: flex;
      align-items: center;
      justify-content: center;
      min-height: 100dvh;
      margin: 0;
      padding: 1.5rem 1rem;
    }
    .card {
      background-color: var(--nuvem-surface-card);
      border: 1px solid var(--nuvem-border-subtle);
      border-radius: 24px;
      padding: clamp(1.75rem, 3.5vw, 2.25rem);
      width: 100%;
      max-width: 28rem;
      box-shadow: 0 24px 60px rgba(0, 0, 0, 0.55);
      text-align: center;
    }
    .card-header {
      padding-bottom: 1.15rem;
      margin-bottom: 1.5rem;
      border-bottom: 1px solid var(--nuvem-border-subtle);
    }
    .wordmark {
      max-height: 38px;
      width: auto;
      display: inline-block;
    }
    .slogan {
      color: var(--nuvem-pink);
      font-family: "Sora", "Poppins", sans-serif;
      font-weight: 600;
      font-size: 0.875rem;
      margin: 0.65rem 0 0;
    }
    .description {
      font-size: 0.92rem;
      line-height: 1.6;
      color: var(--nuvem-muted);
      margin: 0 0 1.65rem;
    }
    .error {
      background: rgba(127, 29, 29, 0.55);
      border: 1px solid #991b1b;
      color: #fecaca;
      padding: 0.75rem 0.9rem;
      border-radius: 8px;
      font-size: 0.85rem;
      line-height: 1.45;
      margin-bottom: 1.25rem;
      text-align: left;
    }
    .google-btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 0.65rem;
      width: 100%;
      min-height: 46px;
      padding: 0.75rem 1.1rem;
      border-radius: 8px;
      background-color: var(--nuvem-pink);
      border: 1px solid var(--nuvem-pink);
      color: var(--nuvem-white);
      font-family: "Poppins", sans-serif;
      font-size: 0.95rem;
      font-weight: 600;
      text-decoration: none;
      transition: opacity 0.15s ease, transform 0.1s ease;
    }
    .google-btn:hover,
    .google-btn:focus-visible {
      opacity: 0.92;
    }
    .google-btn:active {
      transform: translateY(1px);
    }
    .google-icon {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 24px;
      height: 24px;
      border-radius: 50%;
      background: #FFFFFF;
      flex-shrink: 0;
    }
  </style>
</head>
<body>
  <main class="card">
    <div class="card-header">
      <img class="wordmark" src="/assets/wordmark_white.png" alt="Nuvem Jr." />
      <p class="slogan">Viva o novo. Experimente o inusitado!</p>
    </div>
    <p class="description">Entre com sua conta Google institucional ou com um e-mail externo autorizado para acessar o portal de documentação do ERP.</p>
    ${errorMsg ? `<div class="error" role="alert">${escapeHtml(errorMsg)}</div>` : ""}
    <a class="google-btn" href="${escapeHtml(startUrl)}">
      <span class="google-icon" aria-hidden="true">
        <svg width="15" height="15" viewBox="0 0 24 24">
          <path fill="#4285F4" d="M23.49 12.27c0-.79-.07-1.54-.19-2.27H12v4.51h6.47c-.29 1.48-1.14 2.73-2.4 3.58v3h3.86c2.26-2.09 3.56-5.17 3.56-8.82z"/>
          <path fill="#34A853" d="M12 24c3.24 0 5.95-1.08 7.93-2.91l-3.86-3c-1.08.72-2.45 1.16-4.07 1.16-3.13 0-5.78-2.11-6.73-4.96H1.29v3.09C3.26 21.3 7.31 24 12 24z"/>
          <path fill="#FBBC05" d="M5.27 14.29A7.18 7.18 0 0 1 4.9 12c0-.8.14-1.57.37-2.29V6.62H1.29A11.98 11.98 0 0 0 0 12c0 1.94.46 3.77 1.29 5.38l3.98-3.09z"/>
          <path fill="#EA4335" d="M12 4.75c1.77 0 3.35.61 4.6 1.8l3.42-3.42C17.95 1.19 15.24 0 12 0 7.31 0 3.26 2.7 1.29 6.62l3.98 3.09c.95-2.85 3.6-4.96 6.73-4.96z"/>
        </svg>
      </span>
      Login com Google
    </a>
  </main>
</body>
</html>`;
  return new Response(html, {
    status,
    headers: {
      "Content-Type": "text/html; charset=utf-8",
      "Cache-Control": "no-store",
      "X-Frame-Options": "DENY",
      "X-Content-Type-Options": "nosniff",
    },
  });
}

function redirect(location, cookies = []) {
  const headers = new Headers({
    Location: location,
    "Cache-Control": "no-store",
  });
  for (const cookie of cookies) {
    headers.append("Set-Cookie", cookie);
  }
  return new Response(null, { status: 302, headers });
}

export async function onRequest(context) {
  const { request, env, next } = context;
  const url = new URL(request.url);

  if (!AUTH_ENABLED) {
    if (url.pathname.startsWith("/_auth/")) {
      return redirect("/");
    }
    return next();
  }

  const isHttps = url.protocol === "https:";
  const callbackUrl = `${url.origin}/_auth/callback`;

  if (PUBLIC_ASSETS.has(url.pathname)) {
    return next();
  }

  if (url.pathname === "/_auth/logout") {
    return redirect("/_auth/login", [
      buildCookieHeader(SESSION_COOKIE_NAME, "", 0, isHttps),
      buildCookieHeader(OAUTH_COOKIE_NAME, "", 0, isHttps),
    ]);
  }

  if (!env.GOOGLE_CLIENT_ID || !env.GOOGLE_CLIENT_SECRET || !env.SESSION_SECRET) {
    return renderLoginPage(
      "/",
      "Autenticação indisponível: configure GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET e SESSION_SECRET no Cloudflare Pages.",
      500
    );
  }

  if (url.pathname === "/_auth/login") {
    const nextPath = safeRedirect(url.searchParams.get("next") || "/");
    const existing = await verifySignedToken(
      getCookie(request, SESSION_COOKIE_NAME),
      env.SESSION_SECRET
    );
    if (existing) {
      return redirect(nextPath);
    }
    return renderLoginPage(nextPath);
  }

  if (url.pathname === "/_auth/start") {
    const nextPath = safeRedirect(url.searchParams.get("next") || "/");
    const state = randomBase64Url(24);
    const codeVerifier = randomBase64Url(32);
    const codeChallenge = await computePkceChallenge(codeVerifier);

    const oauthToken = await createSignedToken(
      { state, codeVerifier, nextPath },
      env.SESSION_SECRET,
      OAUTH_TTL_SECONDS
    );

    const authUrl = new URL(GOOGLE_AUTH_URL);
    authUrl.searchParams.set("client_id", env.GOOGLE_CLIENT_ID);
    authUrl.searchParams.set("redirect_uri", callbackUrl);
    authUrl.searchParams.set("response_type", "code");
    authUrl.searchParams.set("scope", "openid email profile");
    authUrl.searchParams.set("state", state);
    authUrl.searchParams.set("code_challenge", codeChallenge);
    authUrl.searchParams.set("code_challenge_method", "S256");
    authUrl.searchParams.set("prompt", "select_account");

    return redirect(authUrl.toString(), [
      buildCookieHeader(OAUTH_COOKIE_NAME, oauthToken, OAUTH_TTL_SECONDS, isHttps),
    ]);
  }

  if (url.pathname === "/_auth/callback") {
    const clearOauth = buildCookieHeader(OAUTH_COOKIE_NAME, "", 0, isHttps);
    const oauthErr = url.searchParams.get("error");
    if (oauthErr) {
      const resp = renderLoginPage("/", "Login cancelado ou recusado pelo Google.", 401);
      resp.headers.append("Set-Cookie", clearOauth);
      return resp;
    }

    const code = url.searchParams.get("code");
    const returnedState = url.searchParams.get("state");
    const oauthState = await verifySignedToken(
      getCookie(request, OAUTH_COOKIE_NAME),
      env.SESSION_SECRET
    );

    if (!code || !returnedState || !oauthState || returnedState !== oauthState.state) {
      const resp = renderLoginPage("/", "Sessão de login inválida ou expirada. Tente novamente.", 401);
      resp.headers.append("Set-Cookie", clearOauth);
      return resp;
    }

    const nextPath = safeRedirect(oauthState.nextPath);

    try {
      const tokenRes = await fetch(GOOGLE_TOKEN_URL, {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body: new URLSearchParams({
          code,
          client_id: env.GOOGLE_CLIENT_ID,
          client_secret: env.GOOGLE_CLIENT_SECRET,
          redirect_uri: callbackUrl,
          grant_type: "authorization_code",
          code_verifier: oauthState.codeVerifier,
        }),
      });

      if (!tokenRes.ok) {
        const resp = renderLoginPage(nextPath, "Não foi possível validar o login no Google.", 401);
        resp.headers.append("Set-Cookie", clearOauth);
        return resp;
      }

      const tokenData = await tokenRes.json();
      const accessToken = tokenData && tokenData.access_token;
      if (!accessToken) {
        const resp = renderLoginPage(nextPath, "Resposta inválida do Google ao gerar token.", 401);
        resp.headers.append("Set-Cookie", clearOauth);
        return resp;
      }

      const userRes = await fetch(GOOGLE_USERINFO_URL, {
        headers: { Authorization: `Bearer ${accessToken}` },
      });
      if (!userRes.ok) {
        const resp = renderLoginPage(nextPath, "Não foi possível consultar seu perfil Google.", 401);
        resp.headers.append("Set-Cookie", clearOauth);
        return resp;
      }

      const userinfo = await userRes.json();
      const authCheck = isAuthorizedUser(userinfo, env);
      if (!authCheck.allowed) {
        const resp = renderLoginPage(nextPath, authCheck.reason, 403);
        resp.headers.append("Set-Cookie", clearOauth);
        return resp;
      }

      const sessionToken = await createSignedToken(
        { email: authCheck.email, name: userinfo.name || authCheck.email },
        env.SESSION_SECRET,
        SESSION_TTL_SECONDS
      );

      return redirect(nextPath, [
        clearOauth,
        buildCookieHeader(SESSION_COOKIE_NAME, sessionToken, SESSION_TTL_SECONDS, isHttps),
      ]);
    } catch {
      const resp = renderLoginPage(nextPath, "Erro ao comunicar com o Google. Tente novamente.", 502);
      resp.headers.append("Set-Cookie", clearOauth);
      return resp;
    }
  }

  const session = await verifySignedToken(
    getCookie(request, SESSION_COOKIE_NAME),
    env.SESSION_SECRET
  );
  if (session) {
    return next();
  }

  const target = encodeURIComponent(url.pathname + url.search);
  return redirect(`/_auth/login?next=${target}`);
}
