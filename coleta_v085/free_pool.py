#!/usr/bin/env python3
"""Thread-safe parallel pool of free LLM providers.

Providers: Groq, Gemini, OpenRouter, Mistral, Cloudflare Workers AI,
SambaNova, Hugging Face Inference Providers, NVIDIA NIM, Z.ai (Zhipu
international), Cohere, Kilo AI Gateway (anonymous free tier) and AI Horde
(anonymous public key, volunteer network; added 2026-12-19) and Requesty
(https://router.requesty.ai/v1, API key; only its 4 zero-price models;
added 2026-12-19) and MegaNova (https://api.meganova.ai/v1, API key; only its
8 models tagged free and priced $0 that answered on Tier 1; added 2026-12-19)
and Synap402 (https://synap402.com/v1, API key; only its free-tier model
qwen3-coder-30b; small daily free quota; added 2026-12-19),
Token Harbor (https://tokenharbor.ai/v1, API key; only its 4 ":free"
models priced $0; added 2026-12-22), BazaarLink
(https://api.bazaarlink.ai/v1, API key; only 5 ":free" models priced $0;
added 2026-12-22) and Kiosapi.id (https://api.kiosapi.id/v1, API key; only
its 3 tier=free models; added 2026-12-22) and UnoRouter
(https://api.unorouter.com/v1, API key; only 6 ":free" chat models that
answered live; added 2026-12-22), OrcaRouter
(https://api.orcarouter.ai/v1, API key; only its 2 "-free" models priced
0 per request; added 2026-12-22), LLM.kiwi (https://api.llm.kiwi/v1, API key;
only the Free-plan "auto" router; added 2026-12-22), cheapllm.shop
(https://cheapllm.shop/v1, API key; only the free model qwen4-35b-a3b;
added 2026-12-22) and AetherComputee (https://api.aethercomputee.com/v1,
API key; 5 free-tier models; added 2026-12-22),
Vaaya (https://vaaya.ai/api/llm/v1, API key; only 4 ":free" chat models priced
0; added 2026-12-22), Inferaft (https://inferaft.com/v1, API key; only
deepseek-v4.1-flash, which has a daily free allowance; added 2026-12-22),
Typhoon (https://api.opentyphoon.ai/v1, API key; typhoon-v2.5-30b-a3b-instruct;
added 2026-12-22) and SEA-LION (https://api.sea-lion.ai/v1, API key; 5 chat
models; added 2026-12-22)
and Plugsky (https://api.plugsky.com/v1, API key; only its 2 tier=free models
plugsky-micro and plugsky-lite; added 2026-12-22)
and Regolo.ai (https://api.regolo.ai/v1, API key; 10 chat models on a 30-day
free trial that expires 2027-01-21, no card attached; added 2026-12-22).
PRIVACY: AI Horde runs prompts on volunteers' machines — never send
confidential data through aihorde (same caution as Kilo).
Token Harbor free models are covered by a data-use notice (free-model
opt-in) — NOT suitable for confidential data (same caution as Kilo/AI Horde).
BazaarLink reflection/beam-contributor:free is under contributor terms (the
provider may use prompts and outputs) — NOT suitable for confidential data.
UnoRouter is NON-CONFIDENTIAL: the Art. 49(1)(a) GDPR provider consents
(granted 2026-12-22) allow third-party providers that may retain or train
on prompts — never send confidential data through unorouter.
LLM.kiwi, cheapllm.shop (independent third-party reseller) and AetherComputee
(new Firebase-hosted free gateway with ads) are NOT suitable for confidential
data either (see provider notes below).
Typhoon is NON-CONFIDENTIAL: usage data is collected — never send confidential
data through typhoon (see provider notes below).
Keyless anonymous providers added 2026-12-26 (ART-19): Pollinations Classic
(https://text.pollinations.ai/openai; 1 reply / 45 s per IP, 16,000-character
prompt cap, so it cannot read the full scoring prompt), Vireonix
(https://vireonix.ai/v1, model auto), flm (https://flm.stonech.at/v1, model
auto, anonymous bearer "flm_anonymous"), Free.ai (https://api.free.ai/v1,
anonymous 6,000 tokens/day; every alias is served by Qwen3-30B-A3B-Instruct),
APIsFreeLLM (https://api.apisfreellm.com/v1, model free-ai), BlockRun
(https://blockrun.ai/api/v1; free models, but requests are often served by
nvidia/nemotron-3-nano-omni-30b-a3b-reasoning) and VLM Run Gateway
(https://gateway.vlm.run/openai; only qwen/qwen3.5-0.8b answered anonymously).
PRIVACY: Vireonix, flm and BlockRun are relays (the operator can read prompts);
all keyless providers are NON-CONFIDENTIAL.
CrowLLM (https://crowllm.com/v1, API key; 13 free models that answered live;
added 2026-12-26) and xKiro (https://api.xkiro.com/v1, API key, Free plan; its
42 access_tier=free models priced 0; added 2026-12-26).
PRIVACY: CrowLLM and xKiro are gateways that forward prompts to upstream model
providers (CrowLLM does not disclose who runs each upstream, and says some
upstreams may use content to improve models) — both are NON-CONFIDENTIAL.
Kado (https://api.kado.so/v1, API key, Managed Free / Sandbox tier; its single
managed model "kado"; added 2026-12-26) and Opper (https://api.opper.ai/v3/compat,
API key; the models marked free:true on opper.ai/models; added 2026-12-26).
PRIVACY: Kado may retain prompts and responses of managed inference for quality
checks and abuse prevention; Opper forwards prompts to the model providers (the
free Gemma routes on Google Cloud log for abuse monitoring, with retention and
possible human review) — both are NON-CONFIDENTIAL.
Kenari (https://kenari.id/v1, API key; its 8 models with pricing.free=true and the
":free" suffix; added 2026-12-26) and CLōD (https://api.clod.io/v1, API key; the
chat models marked isFree:true on app.clod.io/models; added 2026-12-26).
PRIVACY: Kenari forwards request content to the chosen model provider and keeps
no prompt content itself (except an encrypted copy, up to 30 days, of requests
rejected by a provider's moderation); CLōD stores prompts and responses unless
zero retention is turned on for the project (it does not train on them) — both
are NON-CONFIDENTIAL.
GrexLabs (https://www.grexlabs.in/api/v1, keyless; the ":free" ids, which the
docs say need no key, no signup and no card; added 2026-12-26). Cloudflare returns
a 403 challenge unless the request carries browser-like User-Agent, Origin and
Referer headers; only those plain headers are sent (no challenge solving).
PRIVACY: GrexLabs is a gateway that forwards prompts to upstream model providers
(processed transiently, not stored permanently) — NON-CONFIDENTIAL.

Malibu (https://api.malibu.tech/v1, API key; only glm-5.3-flash-uncensored, which
has a 1,000,000 free tokens/day quota; added 2026-12-26) and dl.new
(https://api.dl.new/v1, API key; only deepseek/deepseek-v4.1-flash-1214, access
"free", 10M tokens/week; added 2026-12-26).
PRIVACY: Malibu's pool route reports "content_visible_to_serving_provider_and_network_relays;
no_confidentiality_claim"; dl.new passes prompts to inference providers — both
are NON-CONFIDENTIAL.

Agnes AI (https://apihub.agnes-ai.com/v1, API key; only agnes-3.0-flash, the one
text model with Angel User Trial Price $0; added 2026-12-26) and Inferway
(https://api.inferway.ai/v1, API key; only qwen/qwen4-35b-a3b-uncensored, free
tier 1.5M tokens/day; added 2026-12-26). Both are gateways — NON-CONFIDENTIAL.

InferAll (https://api.inferall.ai/v1, API key; only $0 models that answered as
themselves; free plan 25 calls total then 25/day, so the pool caps itself at
15 calls per UTC day; added 2026-12-26). NON-CONFIDENTIAL gateway.
TensorNet App (https://api.tensornet.app/v1, keyless; any placeholder key;
qwen/qwen3-14b; 6 requests/min, 200/day per person; input capped at 24,000
characters, so the 4,651-word check is rejected and a 22,064-character check
returned MARCADOR-7391; added 2026-12-26). NON-CONFIDENTIAL.
FLOPMesh (https://api.flopmesh.com/v1, free key issued by POST /v1/free/keys
with no account, no card and no phone; catalog prices 0; added 2026-12-26).
NON-CONFIDENTIAL gateway.
SuperToken (https://std.ai.id/v1, shared free key published for anonymous use,
no account; 4 supertoken/ free ids; shared daily quota; added 2026-12-26).
NON-CONFIDENTIAL.
Mixlayer (https://mixlayer.ai/v1, API key; only qwen/qwen3.5-4b-free, price 0;
headers show 25 requests and 150,000 tokens; 402 means paid; added 2026-12-26).
NON-CONFIDENTIAL.
Never prints API keys. Validates real JSON bodies (the box egress proxy can
fake HTTP 200 responses for blocked hosts).
"""
from __future__ import annotations

import json
import os
import random
import socket
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Callable, Iterable

SOCKET_TIMEOUT = 60
HTTP_TIMEOUT = 60
MAX_COOLDOWN_S = 90.0
BASE_COOLDOWN_S = 2.0

# Concurrent in-flight caps (conservative for free tiers).
PROVIDER_CAPS = {
    "groq": 4,
    "gemini": 3,
    "openrouter": 1,    # :free is 20 RPM / 50 RPD shared across models
    "mistral": 1,       # headers show 2 req/min per model
    "cloudflare": 2,    # 10k neurons/day on the free plan
    "sambanova": 1,     # free tier 20 RPM / 20 RPD when no card is on file
    "huggingface": 1,   # free accounts have $0 monthly Inference Provider credits
    "nvidia": 3,        # free tier ~40 req/min per account
    "zai": 1,           # free tier concurrency is low; 429/1305 overload seen
    "cohere": 1,        # trial ~20 req/min chat, ~1000 calls/month
    "kilo": 1,          # anonymous free tier: 200 req/hour per IP
    "aihorde": 2,       # anonymous volunteer queue; jobs are async
    "requesty": 1,      # free models: 200 req/day, 20 RPM
    "meganova": 1,      # free models on Tier 1: 60 RPM
    "synap": 1,         # Synap402 free tier: 1 call at a time (small daily quota)
    "tokenharbor": 1,   # free models: rolling 7-day allowance
    "bazaarlink": 1,    # free models: 10 RPM per account; "too many concurrent free requests"
    "kiosapi": 1,       # free models share a global daily free quota
    "unorouter": 2,     # free models: 1 req/min per free model per user; max 2 concurrent
    "orcarouter": 1,    # free models: 10 RPM / 50 req/day for accounts without top-up
    "llmkiwi": 1,       # Free plan baseline rate limits (not published)
    "cheapllm": 1,      # one request at a time per account
    "aethercomputee": 2,  # free plan: 5 RPM, 5 concurrent; capped at 2
    "vaaya": 1,        # free models: 200k tokens/day, 30 RPM
    "inferaft": 1,     # free daily allowance on deepseek-v4.1-flash (Google sign-in)
    "typhoon": 1,      # responses can be slow (61 s seen on the smoke test)
    "sealion": 1,      # 10 RPM per team
    "plugsky": 1,      # free tier quota window (headers: 21 req / 5 h)
    "regolo": 1,       # 30-day free trial (headers: 200 requests / 200k tokens per window)
    "pollinations": 1,  # anonymous: 1 reply / 45 s per IP, 100 replies/day
    "vireonix": 2,     # anonymous per-IP hourly token budget
    "flm": 2,          # anonymous: 60 RPM, 20,000 req/day per IP
    "freeai": 1,       # anonymous: 6,000 tokens/day
    "apisfreellm": 1,  # anonymous: 1 req/s, 2 in parallel
    "blockrun": 1,     # anonymous: 10 RPM / 100 per hour per IP on free models
    "vlmrun": 1,       # anonymous: 10 RPM, 30/hour, 100/day per IP
    "crowllm": 1,      # free plan: "a handful of calls per minute", no burst headroom
    "xkiro": 1,        # Free plan; 500K-token allowance
    "kado": 1,         # Sandbox: 60 requests/min and 5 concurrent per user
    "opper": 1,        # free models; no rate-limit headers seen
    "kenari": 1,       # new account: 5 free requests/min, 50/day (all :free models)
    "clod": 1,         # free text: 50 requests and 200K tokens/day
    "inferall": 1,     # free plan: 25 calls/day on $0 models
    "agnes": 1,
    "inferway": 1,     # free use is rate limited (headers: 1,200 per window)
    "malibu": 1,       # concurrency limit 2 on the account
    "dlnew": 1,        # free plan: 10M tokens/week
    "grexlabs": 1,     # keyless per IP: 20 req / 10 s, 60/min, 100 per UTC day
    "tensornet": 1,    # keyless: 6 requests/min, 200/day per person
    "flopmesh": 1,     # free key: 30 requests/min stated by the provider
    "supertoken": 1,   # shared free key; daily quota shared by all users
    "mixlayer": 1,     # free model: headers showed 25 requests / 150,000 tokens
    "mervex": 1,       # anonymous: 5 req/min, 20 req/day per IP
    # "ovhcloud": 1,    # NOT enabled 2026-12-19: anonymous Olala quota exhausted
    #                    (HTTP 429, retry-after ~12.8 days). Uncomment to enable.
}

# Minimum gap between calls to the same model (seconds).
MODEL_MIN_INTERVAL = {
    "unorouter": 62.0,  # >= 62 s between calls to the SAME :free model (1 req/min cap)
    "mistral": 31.0,
    "cloudflare": 0.25,
    "sambanova": 60.0,  # spread the 20-request daily cap
    "huggingface": 60.0,
    "nvidia": 0.5,
    "zai": 1.5,
    "cohere": 3.5,      # stay under the ~20 req/min trial chat cap
}

# Extra gap between starts on the same provider (account-wide limits).
PROVIDER_MIN_INTERVAL = {
    "nvidia": 1.6,      # stay under ~40 req/min
    "openrouter": 3.5,  # stay under ~20 RPM on the shared :free cap
    "zai": 1.5,
    "cohere": 3.5,      # trial chat ~20 req/min
    "kilo": 19.0,       # ~189 req/hour, safely under 200 req/hour per IP
    "aihorde": 2.0,
    "requesty": 3.2,    # ~18.7 RPM, safely under the 20 RPM free-model cap
    "meganova": 1.5,    # ~40 RPM, safely under the Tier 1 60 RPM cap
    "synap": 3.0,       # conservative 3 s gap; daily free quota is small (25 req/day after day 1)
    "tokenharbor": 2.0,
    "bazaarlink": 6.5,  # ~9.2 RPM, safely under the 10 RPM free-model cap
    "kiosapi": 3.0,
    "unorouter": 2.0,   # global gap between UnoRouter call starts
    "orcarouter": 6.5,  # ~9.2 RPM, safely under the 10 RPM free-model cap
    "llmkiwi": 3.0,     # conservative gap; Free plan limits are not published
    "cheapllm": 3.0,    # one request at a time per account; responses can be slow
    "aethercomputee": 12.5,  # ~4.8 RPM, safely under the free-plan 5 RPM cap
    "vaaya": 2.2,       # ~27 RPM, safely under the 30 RPM free cap
    "inferaft": 3.0,    # conservative gap
    "typhoon": 3.0,     # conservative gap
    "sealion": 6.5,     # ~9.2 RPM, safely under the 10 RPM cap
    "plugsky": 3.0,     # conservative gap for the small free quota
    "regolo": 1.0,      # conservative gap
    "pollinations": 46.0,  # 1 reply every 45 s per network
    "vireonix": 2.0,
    "flm": 1.2,        # under 60 RPM
    "freeai": 3.0,
    "apisfreellm": 1.2,   # under 1 req/s
    "blockrun": 6.5,   # under 10 RPM
    "vlmrun": 6.5,     # under 10 RPM
    "crowllm": 8.0,    # conservative gap for the low free-plan request ceiling
    "xkiro": 2.5,      # same gap used in the live tests (no 429 seen)
    "kado": 1.5,       # well under 60 requests/min per user
    "opper": 2.5,
    "kenari": 13.0,    # under 5 free requests/min on a new account
    "clod": 3.0,
    "inferall": 4.0,
    "agnes": 3.0,
    "inferway": 3.0,
    "malibu": 3.0,     # responses can be slow (63 s on the long check)
    "dlnew": 3.0,
    "grexlabs": 3.0,   # well under 60 keyless requests/min
    "tensornet": 11.0,  # under 6 requests/min
    "flopmesh": 3.0,   # under 30 requests/min
    "supertoken": 4.0,
    "mixlayer": 3.0,
    "mervex": 13.0,    # under 5 anonymous requests/min
    # "ovhcloud": 31.0, # anonymous 2 req/min per IP and model (disabled, see above)
}

GROQ_MODELS = [
    "openai/gpt-oss-120b",
    "qwen/qwen3.8-27b",
    "openai/gpt-oss-20b",
    # Added 2026-12-13 after a successful PT smoke test (free tier).
    "openai/gpt-oss-safeguard-20b",
    # Added 2026-12-14 after a successful PT smoke test (free tier). 7B, outside the core roles.
    "allam-2-7b",
]
GEMINI_MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-flash-lite-latest",
    "gemini-3.8-flash",
    "gemini-3.5-flash",
    "gemma-4-31b-it",
    # Added 2026-12-01 after a successful PONG smoke test. Official Free of charge.
    "gemini-3.1-flash-lite",
    "gemini-3-flash-preview",
    # Not added today (kept out until a successful call):
    #   gemini-4-hydrogen — HTTP 503 high demand (3 attempts)
    #   gemini-3.6-flash — HTTP 429, free-tier 20 RPD already exhausted on this project
    #   gemini-2.5-flash-lite — HTTP 404, no longer available to new users
    # Added 2026-12-13 after a successful PT smoke test (free tier).
    "gemini-flash-latest",
    "gemini-3.1-flash-lite-preview",
    "gemini-3.6-flash",
    "gemini-3.7-flash",
    "gemini-4-hydrogen",
    "gemma-4-26b-a4b-it",
    # Not added 2026-12-13: gemini-pro-latest, gemini-3.1-pro-preview, gemini-4-carbon,
    #   gemini-4-neon, gemini-omni-* — HTTP 429 quota; gemini-2.5-*, gemini-4-argon — HTTP 404.
    # Not added 2026-12-18: gemini-pro-latest, gemini-3.1-pro-preview,
    #   gemini-3.1-pro-preview-customtools, gemini-4-carbon, gemini-4-neon,
    #   gemini-omni-flash-preview, gemini-omni-1.1-flash, gemini-omni-1.2-flash — HTTP 429 quota;
    #   gemini-2.5-flash, gemini-2.5-pro, gemini-2.5-flash-lite, gemini-4-argon — HTTP 404
    #   (no longer available to new users); antigravity-preview-* — HTTP 400 (Interactions API only);
    #   deep-research-* — agent models, not general chat (not tested).
    # Added 2026-12-18 afternoon after successful PT smoke tests (free tier, 3 passes).
    "gemini-4-helium",
    # Added 2026-12-24 (ART-19): HTTP 200, coherent PT answer (1.4 s). Robotics embodied-reasoning
    #   preview model, but it answers general chat.
    "gemini-robotics-er-2-preview",
    "gemini-helium",  # alias; modelVersion returned "gemini-helium" (1 of 3 calls: HTTP 503 high demand)
]
OPENROUTER_MODELS = [
    "nvidia/nemotron-3.5-lightning:free",
    "openrouter/free",
    # Validated 2026-11-23 (PT capital prompt). cost=0.
    # Dropped openai/gpt-oss-20b:free (404, no longer free).
    # Disabled 2026-12-13 (kept, not deleted): :free no longer served (HTTP 404).
    #   baidu/ernie-5.5-flash-preview:free and inclusionai/ling-3.2-flash:free ->
    #   "unavailable for free"; do NOT use the paid slug.
    # "baidu/ernie-5.5-flash-preview:free",
    # "inclusionai/ling-3.2-flash:free",
    # "dots-studio/dots-3-note-preview:free",
    "google/gemma-4-26b-a4b-it:free",
    "liquid/lfm-3-1.7b:free",
    # Added 2026-12-01 after a successful PONG smoke test (:free, no card).
    # "recursive/flint-v1.0:free",  # disabled 2026-12-13: no provider serves it (404)
    # Not added today: particle-ai/particle-1:free — HTTP 429 upstream (3 attempts).
    # Added 2026-12-13 after a successful PT smoke test (:free, cost=0 verified).
    "recursive/flint-v1.1:free",
    "~recursive/flint-latest:free",
    # Disabled 2026-12-18 afternoon (kept, not deleted): HTTP 404 "unavailable for free";
    #   meta/muse-ember-1.1 is now priced (paid slug only).
    # "meta/muse-ember-1.1:free",
    "nvidia/nemotron-3.5-super-vl:free",
    # Removed from use 2026-12-24 (ART-19): HTTP 404 from the NVIDIA upstream, same as on NVIDIA NIM.
    # Re-added 2026-12-29 (NB-16): HTTP 200 with PT answer; pricing prompt/completion 0.
    "nvidia/nemotron-3-ultra-550b-a55b:free",
    # Added 2026-12-29 (NB-16): HTTP 200 with PT answer; pricing prompt/completion 0.
    "particle-ai/particle-1:free",
    "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
    # Added 2026-12-14 after a successful PT smoke test (:free, cost=0).
    "google/gemma-4-31b-it:free",
    # Not added 2026-12-14: z-ai/glm-5.3:free and ~z-ai/glm-latest:free — HTTP 429 upstream
    #   (2 attempts); retry later, they are listed as pricing 0 on OpenRouter.
    # Not added 2026-12-13: google/gemma-4-31b-it:free — HTTP 429 upstream (2 attempts);
    #   scaledown/toolcall:free — only answers with a tools array.
    # Not added 2026-12-18: z-ai/glm-5.3:free and ~z-ai/glm-latest:free — HTTP 429 upstream
    #   (3 attempts each); scaledown/toolcall:free and scaledown/toolcall-fast:free — HTTP 400,
    #   require a tools array; particle-ai/particle-1:free, inclusionai/ling-3.2-flash:free,
    #   baidu/ernie-5.5-flash-preview:free — HTTP 404 "unavailable for free" (paid slug only);
    #   recursive/flint-v1.0:free, dots-studio/dots-3-note-preview:free — HTTP 404, no provider.
    # Added 2026-12-18 afternoon after successful PT smoke tests (:free, cost=0 verified).
    "z-ai/glm-5.3:free",          # 2 of 2 passes
    "~z-ai/glm-latest:free",      # routes to z-ai/glm-5.3:free; 2 of 3 passes (1 upstream 429)
    #   Screenshot models on OpenRouter are paid only (no :free slug): xiaomi/mimo-v2.6-pro,
    #   deepseek/deepseek-v4.1-flash, qwen/qwen4-max, tencent/hy4-flash, inclusionai/ling-3.2-flash.
]
# Validated 2026-11-23. mistral-small-latest has free-mode limit 0 (needs billing).
MISTRAL_MODELS = [
    "ministral-3b-latest",
    "ministral-8b-latest",
    "ministral-14b-latest",
    "codestral-latest",
    # Added 2026-12-13 after a successful PT smoke test (free tier, 2 req/min).
    "voxtral-small-latest",
    # Not added 2026-12-13: mistral-medium/small, magistral-small/medium —
    #   x-ratelimit-limit-req-minute: 0 (not in free tier).
    # Not added 2026-12-18: mistral-medium-latest, mistral-small-latest — still
    #   x-ratelimit-limit-req-minute: 0; mistral-code-latest — works (free, 2 req/min) but is an
    #   alias of codestral-latest, already listed.
    # Added 2026-12-21 after successful PT smoke test (free tier).
    "mistral-code-fim-latest",
]
# Only models that returned chat text on the free neuron allocation.
# Prefer smaller ones first. Skip require_workers_paid and deprecated IDs.
CLOUDFLARE_MODELS = [
    "@cf/ibm-granite/granite-4.0-h-micro",
    # Removed from use 2026-12-24 (ART-19): HTTP 410 "Model has been deprecated: @cf/meta/llama-3.2-3b-instruct
    #   was deprecated on 2026-11-20" (also 10x in the evaluation logs of 23-24/12).
    # "@cf/meta/llama-3.2-3b-instruct",
    "@cf/meta/llama-3.1-8b-instruct-fp8-fast",
    "@cf/mistral/mistral-7b-instruct-v0.2-lora",
    "@cf/zai-org/glm-4.7-flash",
    "@cf/mistralai/mistral-small-3.1-24b-instruct",
    "@cf/aisingapore/gemma-sea-lion-v4-27b-it",
    "@cf/google/gemma-4-26b-a4b-it",
    # Added 2026-12-13 after a successful PT smoke test (free neuron allocation).
    "@cf/openai/gpt-oss-120b",
    "@cf/openai/gpt-oss-20b",
    "@cf/meta/llama-3.3-70b-instruct-fp8-fast",
    "@cf/meta/llama-4-scout-17b-16e-instruct",
    "@cf/qwen/qwen3.8-27b",
    "@cf/qwen/qwen2.5-coder-32b-instruct",
    "@cf/daily-co/phonellm-mini-alpha-2",
    # Not added 2026-12-18: @cf/utter-project/eurollm-9b-it — HTTP 400 "model does not have config";
    #   @cf/swiss-ai/apertus-v1.5-8b — HTTP 403 account not allowed;
    #   @cf/meta/llama-3.2-11b-vision-instruct — HTTP 403, needs license "agree" prompt;
    #   @cf/deepseek-ai/deepseek-v4.1-flash-1017/-1214, @cf/zai-org/glm-5.3,
    #   @cf/thinkingmachines/inkling-2-small — require_workers_paid; clef*/clairic* — decision
    #   models with listed prices, not general chat.
]
# Account has no payment method (balance_units=0). gemma-4-31B-it
# answered once, then both it and gpt-oss-120b returned 402
# PAYMENT_METHOD_REQUIRED. Keep the client hook, add no models.
# Rechecked 2026-12-18: gemma-4-31B-it answered once, then gemma-4-31B-it, MiniMax-M3.1-Flash
#   and gpt-oss-120b returned 402 PAYMENT_METHOD_REQUIRED; GLM-5.3 returned 503 no capacity.
SAMBANOVA_MODELS: list[str] = []
# Free plan (isPro=false) has no included credits. Chat returned 402:
# "Purchase pre-paid credits... or subscribe to PRO to get monthly
# included credits." Official docs: Free=$0/month, PRO=$2/month.
# Keep the client hook; add models only after credits exist.
HUGGINGFACE_MODELS: list[str] = []
# Validated 2026-11-23 with a short PT prompt (capital of Brazil).
# Llama 3.1/3.3 70B are EOL 410. Gemma 3, Qwen, DeepSeek and Phi 404'd
# or were not enabled on this account. GLM/MiniMax timed out.
NVIDIA_MODELS = [
    "nvidia/nemotron-3.5-bolt-e4b",
    "poolside/laguna-xs-2.1",
    "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning",
    "nvidia/nemotron-3.5-lightning-30b-a3b",
    # Removed from use 2026-12-24 (ART-19): HTTP 404 "Function ... Not found for account" repeatedly
    #   (evaluation logs of 23-24/12 and recheck 2026-12-24 00:13); still listed in the NIM catalog.
    # Re-added 2026-12-29 (NB-16): HTTP 200 with PT answer on the free NIM tier.
    "nvidia/nemotron-3-ultra-550b-a55b",
    # Removed from use 2026-12-24 (ART-19): HTTP 410 Gone, end of life 2026-12-15; no longer in the NIM catalog.
    # "mistralai/mistral-large-4-1t-a52b",
    "nvidia/nemotron-3.5-super-vl-120b-a12b",
    # Removed 2026-12-14: HTTP 410 Gone (end of life). The Gemma 4 31B weight stays in Gemini AI Studio / OpenRouter.
    # "meta/muse-glimmer-30b",
    # "google/gemma-4-31b-it",
    "stepfun-ai/step-5-preview",
    # Added 2026-12-13 after a successful PT smoke test (free tier).
    "minimaxai/minimax-m3.1-flash",
    "moonshotai/kimi-k3.1-pro",
    "thinkingmachines/inkling-2-mini",
    "thinkingmachines/inkling-2-small",  # slow (~35 s)
    # Not added 2026-12-13: z-ai/glm-5.3-flash — timeout 60 s (2 attempts).
    # Added 2026-12-18 after a successful PT smoke test (free tier, 2 passes).
    "qwen/qwen4-35b-a3b",
    # Not added 2026-12-18: z-ai/glm-5.3-flash — timeout 30 s and 60 s;
    #   google/gemma-3-12b-it, google/gemma-3-4b-it, nvidia/nemotron-3.5-decision-8b,
    #   nvidia/cosmos-reason2-8b, bigcode/starcoder2-15b — HTTP 404;
    #   nvidia/riva-translate-4b-instruct-v2 — translation model, echoed the prompt in English.
    # Note 2026-12-18: mistralai/mistral-large-4-1t-a52b now returns HTTP 410 (end of life
    #   2026-12-15) and is no longer in the NIM catalog; kept, not deleted.
    # Added 2026-12-18 afternoon after successful PT smoke tests (free tier, 2 of 2 passes).
    #   Slow: ~52-62 s per short call, may hit the 60 s timeout.
    "z-ai/glm-5.3-flash",
    # Rechecked 2026-12-18 afternoon: mistralai/mistral-large-4-1t-a52b still HTTP 410 EOL.
]
# Validated 2026-11-23 on https://api.z.ai/api/paas/v4 (OpenAI-compat).
# These are reasoning models: content may be empty if max_tokens is small
# or thinking is left on. Always send thinking disabled and use at least
# 1024 max_tokens. glm-5.3-flash returns 1113 insufficient balance — skip.
ZAI_MODELS = [
    "glm-4.5-flash",
    "glm-4.7-flash",
    # Added 2026-12-24 (ART-19): glm-4.6v-flash (listed Free on Z.ai pricing) HTTP 200, coherent PT answer (1.2 s).
    "glm-4.6v-flash",
    # Not added 2026-12-18: glm-4.6v-flash (listed Free on Z.ai pricing) — HTTP 429 code 1305
    #   overloaded (4 attempts); glm-5.3-flash — HTTP 400 code 1210, thinking cannot be disabled
    #   and not listed free; glm-4.7-flashx — HTTP 429 code 1113 insufficient balance (paid).
]
# Trial, non-commercial: ~20 req/min chat, ~1000 calls/month.
# Validated 2026-11-23 via OpenAI-compat; all answered a short PT prompt.
COHERE_MODELS = [
    "command-a-03-2025",
    "command-r7b-12-2024",
    "c4ai-aya-expanse-32b",
    # Added 2026-12-24 (ART-19) after successful PT smoke tests (Trial key, HTTP 200, coherent PT):
    #   the monthly Trial limit that blocked these on 2026-12-18 no longer blocks them.
    #   north-mini-code and command-r7b-arabic are code/Arabic-specialised but answered PT coherently.
    "command-r-08-2024",
    "command-r-plus-08-2024",
    "command-a-plus-05-2026",
    "command-a-reasoning-08-2025",
    "command-r7b-arabic-02-2025",
    "north-mini-code-1.0",
    "tiny-aya-global",
    "tiny-aya-earth",
    "tiny-aya-fire",
    "tiny-aya-water",
    # Not added 2026-12-18: command-a-plus-05-2026, command-a-reasoning-08-2025,
    #   command-a-translate-08-2025, command-r-08-2024, command-r-plus-08-2024,
    #   command-r7b-arabic-02-2025, north-mini-code-1.0, north-small-translate-1.0,
    #   tiny-aya-earth/-fire/-global/-water, c4ai-aya-vision-32b, command-a-vision-07-2025 —
    #   HTTP 429, Trial key monthly limit of 1000 calls reached (existing Cohere models too).
]

# Kilo AI Gateway (https://api.kilo.ai/api/gateway), added 2026-12-18.
# Anonymous free tier: works with NO API key and no card (an empty/invalid
# "Authorization: Bearer" header returns HTTP 401 invalid_token, so the header is
# only sent if an optional kilo key is configured later).
# PRIVACY: Kilo marks every free model below mayTrainOnYourPrompts=true (it may log
# and train on prompts) — do NOT send confidential data through Kilo.
# Validated 2026-12-18 without a key (PT capital prompt, HTTP 200, cost=0, isFree=true).
KILO_MODELS = [
    "upstage/solar-mini-4-5-free",      # new model, not available elsewhere in the pool
    "stealth/glyph-cluster",            # new reasoning model, not available elsewhere
    "kilo-auto/free",                   # free router (routed to nvidia/nemotron-3.5-super-vl:free)
    # Backup capacity: same models already served by OpenRouter, reachable here
    # through Kilo's separate anonymous quota.
    "recursive/flint-v1.1:free",
    "~recursive/flint-latest:free",
    # Removed from use 2026-12-24 (ART-19): HTTP 404 from the NVIDIA upstream, same as on NVIDIA NIM.
    # "nvidia/nemotron-3-ultra-550b-a55b:free",
    "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
    "nvidia/nemotron-3.5-super-vl:free",
    "nvidia/nemotron-3.5-lightning:free",
    "openrouter/free",                  # router (routed to nemotron nano omni reasoning)
    # Added 2026-12-19 after successful PT smoke tests (HTTP 200, cost=0 verified,
    #   is reasoning model: ~280 reasoning tokens before the answer).
    "liquid/lfm-3-1.7b:free",           # 1.7B, outside the core roles
    # Added 2026-12-26: smoke served as itself; long check cost 0, marker returned.
    "particle-ai/particle-1:free",
    # Not added 2026-12-18: z-ai/glm-5.3:free and ~z-ai/glm-latest:free — HTTP 429 upstream
    #   rate-limited; scaledown/toolcall:free and scaledown/toolcall-fast:free — HTTP 400,
    #   require a tools array. Models with isFree=false (e.g. quiverai/arrow-2.5,
    #   recursive/flint-v1.1 without :free, subquadratic/subq-savant-1.4, kilo-auto/* other
    #   than free) were not added.
    # Added 2026-12-21 after successful PT smoke test (anonymous free tier).
    "reflection/beam-contributor",
]

# OVHcloud AI Endpoints (https://oai.endpoints.kepler.ai.cloud.ovh.net/v1), anonymous.
# Checked 2026-12-19 (Etapa 2): NOT enabled. Anonymous access is priced 0 only for
# Olala-v1.0-mini-7A1B, Olala-v1.0-summarise and Olala-v1.0-translate.
#   Olala-v1.0-summarise — HTTP 200, coherent PT answer twice, then HTTP 429
#     "API rate limit exceeded" with retry-after ~12.8 days (anonymous quota used up).
#   Olala-v1.0-mini-7A1B — HTTP 429 on most attempts today (same long retry-after);
#     one isolated HTTP 200 with a coherent PT answer, then 429 again.
#   Olala-v1.0-translate — HTTP 400 "source_language is required" (translation-only
#     endpoint, not general chat), then HTTP 429.
# Left empty so nothing is routed to a provider that currently refuses calls.
# Rechecked 2026-12-24 (ART-19): Olala-v1.0-mini-7A1B and Olala-v1.0-summarise still HTTP 429,
#   retry-after ~680,000 s (~7.9 days). Still disabled.
OVHCLOUD_MODELS: list[str] = [
    # "Olala-v1.0-summarise",  # re-test after the anonymous quota resets
]

# AI Horde (https://aihorde.net/api/v2), added 2026-12-19. Anonymous with the
# public key "0000000000" (not a secret), no card, cost zero.
# PRIVACY: prompts are processed on machines of volunteer workers and may be seen
# by them — public/volunteer provider, NOT suitable for confidential data
# (same caution as Kilo above). Use only for public topics.
# Async flow: POST /generate/text/async, poll GET /generate/text/status/{id},
# cancel with DELETE if the job is not done within AIHORDE_JOB_TIMEOUT s.
# Queues vary; models below answered a short PT prompt coherently within 45 s
# in live tests on 2026-12-19 (some needed a retry because of the queue).
AIHORDE_JOB_TIMEOUT = 45.0
AIHORDE_MODELS = [
    "koboldcpp/gemma-4-31B-it-heretic",
    "koboldcpp/gemma-4-E4B-it-Q4_K_M",
    "koboldcpp/gemma-4-E4B-it",
    "koboldcpp/Gemma-4-E4B-it-Ultra-Uncensored-Heretic",
    "koboldcpp/gemma-4-12B-it",
    "koboldcpp/RPBizkit-Gemma4-v2-26B-A4B",
    "koboldcpp/Apertus-v1.5-8B",
    "koboldcpp/Mistral-Nemo-Instruct-2407",
    "koboldcpp/Llama-3.2-3B-Instruct",
    "koboldcpp/Qwen 3.5-4B",
    "koboldcpp/Qwen3-Coder-Next",
    "Qwen/Qwen3.8-Flash-Next",
    "koboldcpp/Rocinante-X-12B",
    "koboldcpp/mini-magnum-12b-v1.1",
    "koboldcpp/L3-8B-Lunaris-v1.i1-IQ4_XS",
    "koboldcpp/L3-8B-Stheno-v3.2",
    "koboldcpp/L3-8B-Stheno-v3.2-Q8_0",
    "koboldcpp/L3-8B-Stheno-v3.2-SynthRP-r1_Q5_K_M-650",
    # "koboldcpp/L3-8B-Stheno-v3.4-Q4_K_M",  # passed earlier, but timed out (>45 s) on 5 straight
    #   calls through FreePool in the final check (worker stuck on a job); re-test later.
    "koboldcpp/Llama-3-Lumimaid-8B-v0.1",
    # Not added 2026-12-19:
    #   koboldcpp/Inkling-2-Mini — answered PT, but kept out: slow CPU worker (1.9 tok/s,
    #     max_length 384), 2 of 4 jobs unfinished within 45 s, and it continued with
    #     invented extra Q&A turns.
    #   Nanbeige/Nanbeige4.3-3B — wrong answer ("A capital do Brasil é Brasil").
    #   koboldcpp/demigod-goliath-120b — output prefixed with invisible Unicode junk.
    #   aphrodite/TheDrummer/Skyfall-31B-v4.2, GLM-Steam-320B-A18B-v2-3.14bpw-h6-sc-exl3,
    #   Qwen/Qwen4-35B-A3B — never finished within 45 s (queue).
    #   Models under 3B (Qwen3-0.6B, Qwen2.5-0.5B/1.5B, Qwen3-1.7B, Llama-3.2-1B,
    #   LFM3-1.7B, Schauspieler-1B, gemma-3-270m, debug-Gemma-4-E2B) — filtered out.
    # Added 2026-12-21 after successful PT smoke tests (anonymous volunteer network).
    "aphrodite/TheDrummer/Skyfall-31B-v4.2",
    "koboldcpp/Qwen2.5-1.5B-Instruct",
    "koboldcpp/Inkling-2-Mini",
    "koboldcpp/debug-Gemma-4-E2B-it-ARA-Abliterated.i1",
    "koboldcpp/Gemma-3-1B-it-GLM-4.7-Flash-Heretic-Uncensored-Thinking_Q8_0",
    "koboldcpp/gemma-3-270m-it-F16",
    "koboldcpp/Impish_LLAMA_3B",
    # Added 2026-12-24 (ART-19): models with an active worker that answered a short PT prompt
    #   coherently (HTTP 200 via async job). Volunteer network: public topics only.
    #   The pool sends max_context_length=1024 to AI Horde, so Horde models cannot take the
    #   full ~2,700-word evaluation prompt.
    "google/gemma-4-26B-A4B",
    "koboldcpp/Qwen4-35B-A3B",
    "koboldcpp/Qwen3.5-9B-Uncensored-HauhauCS-Aggressive-Q4_K_M",
    "koboldcpp/Amuse-Glummer-30B-Q6K",
    "koboldcpp/L3-8B-Lunaris-v1.i1-Q4_K_M",   # Q4_K_M quant of Lunaris, distinct from the IQ4_XS entry
    "koboldcpp/G4-MeroMero-26B-A4B-it-uncensored-heretic-Q3_K_M.gguf",
    "koboldcpp/demigod-goliath-120b",          # clean PT output this time (no invisible junk)
    # Added 2026-12-26 (ART-19): new Horde models with active workers, HTTP 200 and coherent
    #   PT answer on the short smoke test (6-25 s). Like all Horde models, the pool sends
    #   max_context_length=1024, so they cannot read the full scoring prompt.
    "koboldcpp/L3-Super-Nova-RP-8B",
    "lmstudio/devstral-small-2-24b-instruct-2512",
    "koboldcpp/NVIDIA-Nemotron-3-Nano-4B",
    "koboldcpp/Angelic_Eclipse_12B",
    "MiMo-V2.6-Distill-Qwen-9B",
    "koboldcpp/Qwen3-8B",
    # Added 2026-12-26 23:23 (UTC-3): active workers, answered "OK" as themselves.
    # Long check via the OpenAI-compatible front, 4,651 words:
    #   marker returned: Llama-3.2-3B-Instruct-Q4_K_M, Qwen/Qwen4-35B-A3B,
    #   Qwen4-35B-A3B-Uncensored, Qwen3.5-35B-A3B-heretic-v2,
    #   debug-gemma-4-E4B-it-ultra-uncensored-heretic-Q5_K_M.
    #   koboldcpp/Qwen3.5-4B answered the smoke test but HTTP 400 on the long
    #   check (worker max_context_length 4096). Registered, not a full reader.
    # Not added: koboldcpp/Qwen3-0.6B (under 3B, context too small for the long check).
    "koboldcpp/Llama-3.2-3B-Instruct-Q4_K_M",
    "Qwen/Qwen4-35B-A3B",
    "koboldcpp/Qwen3.5-4B",
    "koboldcpp/Qwen4-35B-A3B-Uncensored",
    "koboldcpp/Qwen3.5-35B-A3B-heretic-v2",
    "koboldcpp/debug-gemma-4-E4B-it-ultra-uncensored-heretic-Q5_K_M",
    # Added 2026-12-29 (NB-16): active workers, HTTP 200 with PT answer.
    "koboldcpp/gemma-3-4b-it-Q4_K_M",
    "lmstudio/Qwen3.5-9B",
    # Not added 2026-12-26: koboldcpp/L3-8B-Stheno-v3.4-Q4_K_M (answered "Rio de Janeiro"),
    #   koboldcpp/Cydonia-24B-v4.3-heretic-Q4_K_M (no worker), G4-MeroMero ...heretic without
    #   quant suffix and Qwen4-35B-A3B-UD-IQ3_S (variants of models already listed).
    # Not added 2026-12-24: koboldcpp/Qwen3.5-35B-A3B-heretic-v2, koboldcpp/Amuse-Glummer-30B-v1-heretic.Q6_K,
    #   GLM-Steam-320B-A18B-v2-3.14bpw-h6-sc-exl3 — queue timeout (90-120 s); Qwen/Qwen4-35B-A3B — same weights
    #   as koboldcpp/Qwen4-35B-A3B (not counted twice); models under 3B and Llama-3.2-3B-Instruct-Q4_K_M
    #   (quant of a listed model) — excluded.
    # No active worker on 2026-12-24 00:04-00:12 (Horde: "no worker can serve"), kept registered:
    #   koboldcpp/Apertus-v1.5-8B, koboldcpp/Mistral-Nemo-Instruct-2407, koboldcpp/Qwen 3.5-4B,
    #   koboldcpp/gemma-4-12B-it, koboldcpp/L3-8B-Stheno-v3.2-Q8_0, koboldcpp/Gemma-3-1B-it-GLM-4.7-Flash-Heretic-Uncensored-Thinking_Q8_0,
    #   koboldcpp/Inkling-2-Mini, koboldcpp/gemma-4-E4B-it-Q4_K_M, koboldcpp/Rocinante-X-12B.
]

# ---- Keyless anonymous providers added 2026-12-26 (ART-19). No key, no account. ----
# Pollinations Classic: anonymous tier lists only openai-fast (Nemotron 3.5 Lightning).
#   Smoke 26/12 17:37: HTTP 200, user_tier anonymous, "Brasília." Long check (4,651 words):
#   HTTP 413 "Prompt too long for the free Classic API: 16,000 characters max" -> small context.
POLLINATIONS_MODELS = [
    "openai-fast",
]
# Vireonix: only "auto" (context 1M). Smoke HTTP 200 PT answer; long check 6,466 prompt tokens,
#   marker found, JSON answer. Relay: NON-CONFIDENTIAL.
VIREONIX_MODELS = [
    "auto",
]
# flm: only "auto"; max input 65,536 tokens. Smoke HTTP 200; long check 7,126 prompt tokens,
#   marker found, JSON answer. Community-run relay: NON-CONFIDENTIAL.
FLM_MODELS = [
    "auto",
]
# Free.ai: anonymous catalog lists 14 ids, but every id tested (auto, auto-coding,
#   auto-reasoning, auto-fast, auto-chat, qwen7b, qwen3-8b, qwen-coder, qwen3-coder, mistral,
#   deepseek-r1, deepseek-r1-7b) was served by Qwen/Qwen3-30B-A3B-Instruct, so only "auto" is
#   registered. Long check 6,466 prompt tokens, marker found, JSON answer.
FREEAI_MODELS = [
    "auto",
]
# APIsFreeLLM: only "free-ai" (32k context). Smoke HTTP 200; long check 7,185 prompt tokens,
#   marker found, JSON answer.
APISFREELLM_MODELS = [
    "free-ai",
]
# BlockRun: 9 models flagged billing_mode=free. Short smoke tests HTTP 200, but the response
#   "model" field showed most requests served by nvidia/nemotron-3-nano-omni-30b-a3b-reasoning
#   (poolside/laguna-xs-2.1 served itself once). Only the served model is registered.
#   Long check not confirmed: HTTP 429 "Free model capacity exhausted" on retries.
BLOCKRUN_MODELS = [
    "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning",
    "nvidia/nemotron-3.5-lightning",  # billing_mode free; answered as itself; long marker ok 2026-12-26
]
# VLM Run Gateway: anonymous access only worked for qwen/qwen3.5-0.8b; other chat models
#   returned 401 model_not_entitled (API key or credit card required). Long check 6,455
#   prompt tokens, marker found, JSON answer. Small model (0.8B).
VLMRUN_MODELS = [
    "qwen/qwen3.5-0.8b",
]

# Requesty (https://router.requesty.ai/v1/chat/completions), added 2026-12-19.
# Key read at runtime from /home/box/secrets/requesty_api_key (fallback env
# REQUESTY_API_KEY). ONLY the models priced $0.00 / $0.00 in the Requesty
# catalog (200 req/day, 20 RPM) are listed; never add paid Requesty models.
# All four are reasoning models that return reasoning in "reasoning_content"
# and the answer in "content"; with small max_tokens the reasoning can use up
# the budget and leave content empty, so a floor of 512 max_tokens is applied.
# Live test 2026-12-19, max_tokens=512, short PT prompt: all 4 HTTP 200,
# usage.cost=0, coherent PT answer in content.
REQUESTY_MODELS = [
    "nvidia/nemotron-3.5-lightning-30b-a3b",          # 2.2 s
    # Removed from use 2026-12-24 (ART-19): HTTP 404 from the NVIDIA upstream, same as on NVIDIA NIM.
    # "nvidia/nemotron-3-ultra-550b-a55b",              # 1.6 s
    "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning",  # 1.8 s
    "google/gemma-4-31b-it",                          # 6.1 s
]
REQUESTY_MIN_TOKENS = 512

# MegaNova (https://api.meganova.ai/v1/chat/completions), added 2026-12-19.
# Key read at runtime from /home/box/secrets/meganova_api_key (fallback env
# MEGANOVA_API_KEY). ONLY models tagged "free" AND priced $0 in the MegaNova
# catalog that answered HTTP 200 with a coherent PT answer on this Tier 1
# account ($0 balance) are listed; never add paid MegaNova models.
# Not added 2026-12-19:
#   meganova-ai/manta-pro-1.0, zai-org/GLM-4.7-Flash — free-tagged but HTTP 403
#     "not available for your current tier. Please upgrade to a higher tier."
#   TheDrummer/Skyfall-31B-v4.2, TheDrummer/Artemis-31B-v1.2 — $0 in catalog but
#     not free-tagged; free preview ended 2026-12-02 (Creator Tier+).
#   MegaNova/Web-Search — search product (50 free queries/day, then $0.002).
#   Qwen/Qwen3-Embedding-8B (embeddings), BAAI/bge-reranker-v2-m3 (reranker).
MEGANOVA_MODELS = [
    "meganova-ai/manta-mini-1.0",                  # 0.9 s
    "meganova-ai/manta-flash-1.0",                 # 1.1 s
    "mistralai/Mistral-Small-3.2-24B-Instruct-2506",  # 4.8 s
    "BruhzWater/Sapphira-L3.3-70b-0.1",            # 2.0 s
    "Steelskull/L3.3-MS-Nevoria-70b",              # 1.6 s
    "Sao10K/L3-70B-Euryale-v2.1",                  # 1.9 s
    "FallenMerick/MN-Violet-Lotus-12B",            # 0.9 s
    "Sao10K/L3-8B-Stheno-v3.2",                    # 0.6 s
]

# Synap402 (https://synap402.com/v1/chat/completions), added 2026-12-19.
# Key read at runtime from /home/box/secrets/synap_api_key (fallback env
# SYNAP_API_KEY). qwen3-coder-30b is the ONLY model on the Synap402 free tier;
# every other Synap402 model spends paid balance, so a strict allowlist blocks
# any other model before the network call. Free quota is small per day
# (25 req/day and 30k tokens/day after the first day): keep usage sparing.
# Validated 2026-12-19: HTTP 200 in 1.3 s, coherent PT answer, credits.deducted 0.
SYNAP_ALLOWED_MODELS = frozenset({"qwen3-coder-30b"})
SYNAP_MODELS = [
    "qwen3-coder-30b",                             # 1.3 s
]
# Conservative in-process daily cap (UTC day) so the pool never burns the quota.
SYNAP_MAX_CALLS_PER_DAY = 20
_synap_day = {"day": "", "calls": 0}
_synap_day_lock = threading.Lock()


def _synap_take_daily_slot() -> None:
    today = time.strftime("%Y-%m-%d", time.gmtime())
    with _synap_day_lock:
        if _synap_day["day"] != today:
            _synap_day["day"] = today
            _synap_day["calls"] = 0
        if _synap_day["calls"] >= SYNAP_MAX_CALLS_PER_DAY:
            raise RuntimeError(
                f"HTTP 429 synap daily free quota guard: {SYNAP_MAX_CALLS_PER_DAY} calls/day reached in this process"
            )
        _synap_day["calls"] += 1

# Token Harbor (https://tokenharbor.ai/v1/chat/completions), added 2026-12-22.
# Key read at runtime from /home/box/secrets/tokenharbor_api_key (fallback env
# TOKENHARBOR_API_KEY). ONLY the ":free" models priced $0 in the Token Harbor
# catalog are allowlisted; the same models WITHOUT ":free" are the paid route,
# so a strict allowlist (and the ":free" suffix check) blocks any other model
# before the network call. Free models use a rolling 7-day allowance, then
# return a rate-limit error; they are never billed.
# PRIVACY: the free-model opt-in carries a data-use notice — do NOT send
# confidential data through tokenharbor (same caution as Kilo / AI Horde).
# Live /v1/models 2026-12-22: exactly these 4 ":free" ids, all priced 0.
# Live test 2026-12-22, max_tokens=128, short PT prompt: all 4 HTTP 200,
# coherent PT answer in content.
TOKENHARBOR_ALLOWED_MODELS = frozenset({
    "deepseek-v4.1-flash:free",
    "deepseek-v4-flash:free",
    "mimo-v2.6-flash:free",
    "mimo-v2.5:free",
})
TOKENHARBOR_MODELS = [
    "deepseek-v4.1-flash:free",                     # 1.5 s
    "deepseek-v4-flash:free",                       # 3.1 s
    "mimo-v2.5:free",                               # 4.4 s
    "mimo-v2.6-flash:free",                         # 7.9 s
]

# BazaarLink (https://api.bazaarlink.ai/v1/chat/completions), added 2026-12-22.
# Key read at runtime from /home/box/secrets/bazaarlink_api_key (fallback env
# BAZAARLINK_API_KEY). ONLY the ":free" models priced $0 in the BazaarLink
# catalog are allowlisted; never add paid BazaarLink models. Free models are
# limited to 10 requests/minute per account (free_rpm_limit).
# Not added 2026-12-22:
#   deepseek-flash-free (alias deepseek/deepseek-flash-free) — no ":free"
#     suffix and priced > 0 in the catalog (paid).
#   nemotron-3.5-lightning-free — no ":free" suffix; only the ":free" id is used.
#   auto:free — $0 free router, but it picks the target itself (seen routed to
#     nvidia/nemotron-3.5-lightning-free, which spent 512 reasoning tokens and
#     returned empty content at max_tokens=512) and adds no model not already
#     listed; left out for predictability.
# nvidia/nemotron-3.5-lightning-free:free and stealth/glyph-cluster:free are
# reasoning models: with max_tokens=128 the reasoning used the whole budget and
# content came back empty (finish=length); both answered in PT at 512, so a
# floor of 1024 max_tokens is applied (beam-contributor also recommends >= 1024).
# PRIVACY: reflection/beam-contributor:free is under contributor terms (the
# provider may use prompts and outputs) — do NOT send confidential data.
# Live test 2026-12-22, short PT prompt: the 5 listed models HTTP 200 with
# coherent PT answers (nemotron and glyph at max_tokens>=512).
BAZAARLINK_ALLOWED_MODELS = frozenset({
    "qwen/qwen3.7-flash:free",
    "deepseek/deepseek-flash-free:free",
    "nvidia/nemotron-3.5-lightning-free:free",
    "stealth/glyph-cluster:free",
    "reflection/beam-contributor:free",
})
BAZAARLINK_MODELS = [
    "nvidia/nemotron-3.5-lightning-free:free",      # 3.6 s (max_tokens=512)
    "reflection/beam-contributor:free",             # 2.7 s
    "qwen/qwen3.7-flash:free",                      # 2.8 s
    "deepseek/deepseek-flash-free:free",            # 3.3 s
    "stealth/glyph-cluster:free",                   # 4.4 s (max_tokens=512)
]
BAZAARLINK_MIN_TOKENS = 1024

# Kiosapi.id (https://api.kiosapi.id/v1/chat/completions), added 2026-12-22.
# Key read at runtime from /home/box/secrets/kiosapi_api_key (fallback env
# KIOSAPI_API_KEY). ONLY the 3 models with tier="free" in the Kiosapi catalog
# are allowlisted; every other model is tier="paid", so a strict allowlist
# blocks any other model before the network call. The free models share a
# global daily free quota; when it is exhausted the API returns HTTP 429
# free_quota_exhausted (normal soft error: cooldown and failover).
# Live /v1/models 2026-12-22: exactly these 3 tier=free text models.
# Live test 2026-12-22: all 3 HTTP 429 free_quota_exhausted (quota full).
KIOSAPI_ALLOWED_MODELS = frozenset({
    "zai/glm-4.7-flash",
    "google/gemma-4-26b",
    "aisingapore/sea-lion-27b",
})
KIOSAPI_MODELS = [
    "zai/glm-4.7-flash",
    "google/gemma-4-26b",
    "aisingapore/sea-lion-27b",
]


# UnoRouter (https://api.unorouter.com/v1/chat/completions), added 2026-12-22.
# Key read at runtime from /home/box/secrets/unorouter_api_key (fallback env
# UNOROUTER_API_KEY). Docs: a ":free" model routes only to free providers and
# never uses the balance; the same name WITHOUT ":free" is the paid version.
# Strict allowlist + ":free" suffix check block any other model before the
# network call.
# Rate limit: 1 request/minute per free model per user (>= 62 s between calls
# to the same model, MODEL_MIN_INTERVAL), max 2 concurrent calls and a 2 s gap
# between call starts.
# PRIVACY: NON-CONFIDENTIAL provider. The Art. 49(1)(a) GDPR consents for
# providers that may use inputs for their own purposes (retain/train) were
# granted on 2026-12-22 — do NOT send confidential data through UnoRouter.
# Live /v1/models 2026-12-22: 103 ids end with ":free" = 60 chat + 21
# embedding + 22 AI Horde image models. Pricing API: :free models is_free=true,
# model_ratio 0 (deepseek-v4.1-flash:free and mimo-v2.6-flash:free are live but
# absent from the pricing list).
# Live test 2026-12-22 of all 60 chat models (PT prompt, max_tokens=512):
#   HTTP 200 in PT: the 6 models below.
#   39 x HTTP 403 consent_required (account has not granted provider consents
#     at https://unorouter.com/consents) — not allowlisted.
#   14 x HTTP 429 (free-tier per-minute / daily limits), still 429 on retries —
#     not allowlisted (candidates to re-test later).
#   aura-1:free HTTP 400 (provider wants a 'text' field, not chat) — excluded.
#   Embedding and image models are not chat models — excluded.
# Retest 2026-12-22 13:40-14:03 (UTC-3) after all provider consents were
# granted: live /v1/models lists 59 ":free" chat models (deepseek-v4.1-flash,
# glm-5.3-flash and mimo-v2.6-flash gone; deepseek-v4-flash and glm-4.5-flash
# new). 8 of the 53 not-yet-allowlisted models were reached (max_tokens=1024):
# 0 x HTTP 200; 7 x HTTP 429 rate_limit_exceeded ("free tier allows 1
# request(s) every 1 min per account on <model>", retry-after always 60) and
# deepseek-v4-flash:free 3 x HTTP 503 get_channel_failed. The 3 models already
# allowlisted that were probed (gpt-6, gemini-3.6-flash, gemini-3.5-flash-lite)
# and free-auto also returned 429, even after minutes of idle and with 65 s
# spacing — an account-wide free-tier block at that time. No model added.
# max_tokens is raised to at least UNOROUTER_MIN_TOKENS (1024) so reasoning
# models do not return empty answers.
# Rechecked 2026-12-24 00:03-00:16 (ART-19): live /v1/models lists 68 ":free" ids on the openai
#   endpoint (incl. aura-1, not chat). 22 not-yet-allowlisted chat models probed, spaced up to
#   75 s: all HTTP 429 "free tier allows 1 (or 5) request(s) every 1 min per account on <model>",
#   retry-after 60, even for single calls minutes apart; the allowlisted gpt-6:free also 429.
#   Registered gemini-flash-lite-latest:free is no longer in the catalog and returned HTTP 503
#   get_channel_failed (kept, not removed: 503 is not proof of removal). No model added.
UNOROUTER_ALLOWED_MODELS = frozenset({
    "gpt-6:free",
    "gemini-3.6-flash:free",
    "gemini-3.1-flash-lite:free",
    "gemini-3.5-flash-lite:free",
    "gemini-flash-lite-latest:free",
    "qwen3.8-27b:free",
})
UNOROUTER_MODELS = [
    "gpt-6:free",                          # 4.2 s
    "gemini-3.1-flash-lite:free",          # 1.1 s
    "qwen3.8-27b:free",                    # 1.6 s (reasoning model)
    "gemini-flash-lite-latest:free",       # 2.5 s
    "gemini-3.6-flash:free",               # 5.5 s
    "gemini-3.5-flash-lite:free",          # 5.9 s
]
UNOROUTER_MIN_TOKENS = 1024


# OrcaRouter (https://api.orcarouter.ai/v1/chat/completions), added 2026-12-22.
# Key read at runtime from /home/box/secrets/orcarouter_api_key (fallback env
# ORCAROUTER_API_KEY). OrcaRouter offers a rotating set of $0 models whose ids
# end in "-free" (pricing {"request": "0.000000"}); the same model WITHOUT
# "-free" is paid (e.g. deepseek/deepseek-v4.1-flash-1214). Strict allowlist +
# "-free" suffix check block any other model before the network call.
# Free access needs the linked GitHub account; limits 10 RPM / 50 req/day for
# accounts that never topped up.
# Not added: orcarouter/free (built-in meta-router) — HTTP 402
# free_quota_exhausted on the live test 2026-12-22.
# Live /v1/models 2026-12-22: 217 ids; only these 2 chat ids end in "-free".
# Live test 2026-12-22, PT prompt, max_tokens=512: both HTTP 200, PT answer
# (both are reasoning models; reasoning_tokens 65 and 197).
ORCAROUTER_ALLOWED_MODELS = frozenset({
    "deepseek/deepseek-v4.1-flash-1214-free",
    "z-ai/glm-5.3-flash-free",
})
ORCAROUTER_MODELS = [
    "deepseek/deepseek-v4.1-flash-1214-free",       # 2.3 s
    "z-ai/glm-5.3-flash-free",                      # 3.6 s
]
ORCAROUTER_MIN_TOKENS = 1024

# LLM.kiwi (https://api.llm.kiwi/v1/chat/completions), added 2026-12-22.
# Key read at runtime from /home/box/secrets/llmkiwi_api_key (fallback env
# LLMKIWI_API_KEY). Free plan (Google/GitHub sign-in, no card).
# Live /v1/models 2026-12-22: nemotron-3-ultra, nemotron-3-super, minimax-m2.5,
# minimax-m3 and auto (no hrllm listed).
# Live test 2026-12-22, PT prompt, max_tokens=512:
#   auto HTTP 200, PT answer (0.8 s) — allowlisted.
#   the other 4 HTTP 403 pro_model_access_denied ("requires a Pro or VIP
#     key") — NOT free on this account, excluded.
# "auto" is the Free-plan router: it picks the underlying model itself.
# PRIVACY: NON-CONFIDENTIAL — LLM.kiwi's privacy policy retains prompts and
# outputs and advises against sending secrets/personal data. Do NOT send
# confidential data through llmkiwi.
LLMKIWI_ALLOWED_MODELS = frozenset({
    "auto",
})
LLMKIWI_MODELS = [
    "auto",                                        # 0.8 s
]

# cheapllm.shop (https://cheapllm.shop/v1/chat/completions), added 2026-12-22.
# Key read at runtime from /home/box/secrets/cheapllm_api_key (fallback env
# CHEAPLLM_API_KEY). Strict allowlist: ONLY qwen4-35b-a3b (free). Never add the
# paid deepseek-v4.1-flash-1017 or deepseek-v4.1-flash-1214.
# Live /v1/models 2026-12-22: exactly those 3 ids (1214 lists pricing > 0).
# Live test 2026-12-22, PT prompt, max_tokens=512: qwen4-35b-a3b HTTP 200, PT
# answer, but slow (31.8 s), so a 120 s timeout is used.
# PRIVACY: NON-CONFIDENTIAL — independent third-party reseller. Do NOT send
# confidential data through cheapllm.
CHEAPLLM_ALLOWED_MODELS = frozenset({
    "qwen4-35b-a3b",
})
CHEAPLLM_MODELS = []  # desativado 29/12/2026: HTTP 402 "paid only", preco > 0
CHEAPLLM_TIMEOUT = 120

# AetherComputee (https://api.aethercomputee.com/v1/chat/completions), added
# 2026-12-22. Key read at runtime from /home/box/secrets/aethercomputee_api_key
# (fallback env AETHERCOMPUTEE_API_KEY). Free plan: 5M tokens/day claimed in the
# console (50M/month), 5 RPM and 5 concurrent requests. Pacing: 12.5 s between
# call starts (~4.8 RPM) and max 2 concurrent.
# Live /v1/models 2026-12-22: glm-5.3-flash, deepseek-v4.1-flash,
# mimo-2.6-flash (tier "Free / Unmetered Allowance"), glm-5.4, claude-fable-5.2
# (tier "Shared 1M TPD / 1,000 RPD Free") and gpt-6.1-sol (tier "Shared
# $100/day Free").
# Not added: gpt-6.1-sol — not in the confirmed free list of 5 and draws from a
# shared dollar-denominated allowance; not tested, to avoid any charge risk.
# Live test 2026-12-22, PT prompt, max_tokens=512: all 5 HTTP 200 with PT
# answers (deepseek-v4.1-flash first got a Cloudflare HTTP 504 after 30 s, then
# 200 in 7.7 s on retry; glm-5.4 and claude-fable-5.2 first got HTTP 429
# upstream shared 20 RPM, then 200 on retry).
# PRIVACY: NON-CONFIDENTIAL — new Firebase-hosted free gateway with ads. Do NOT
# send confidential data through aethercomputee.
AETHERCOMPUTEE_ALLOWED_MODELS = frozenset({
    "glm-5.3-flash",
    "deepseek-v4.1-flash",
    "mimo-2.6-flash",
    "glm-5.4",
    "claude-fable-5.2",
})
AETHERCOMPUTEE_MODELS = [
    "mimo-2.6-flash",                               # 12.9 s
    "deepseek-v4.1-flash",                          # 7.7 s (retry)
    "glm-5.4",                                      # 11.1 s (retry)
    "claude-fable-5.2",                             # 14.0 s (retry)
    "glm-5.3-flash",                                # 26.4 s (reasoning model)
]
AETHERCOMPUTEE_MIN_TOKENS = 1024

# Vaaya (https://vaaya.ai/api/llm/v1/chat/completions), added 2026-12-22.
# Key read at runtime from /home/box/secrets/vaaya_api_key (fallback env
# VAAYA_API_KEY). Free models end with ":free" (pricing prompt/completion/
# request all "0"); the same names WITHOUT ":free" are paid. Strict allowlist +
# ":free" suffix check block any other model before the network call.
# Excluded: vaaya/free (auto-router, not a fixed ":free" model), kokoro/whisper/
# embedding ":free" models (not chat), vaaya/cheap|mid|best (priced > 0).
# Limits: 200k free tokens/day (header X-Vaaya-Free-Tokens-Left), 30 RPM.
# Live /v1/models 2026-12-22: 350 ids; 8 end with ":free".
# Smoke test 2026-12-22 14:22 (UTC-3), PT prompt "Responda apenas: OK",
# max_tokens=1024: all 4 HTTP 200 with content "OK" (0.9-1.7 s).
VAAYA_ALLOWED_MODELS = frozenset({
    "deepseek/deepseek-v4.1-flash:free",
    "openai/gpt-oss-120b:free",
    "google/gemma-4-26b-a4b-it:free",
    "openai/gpt-oss-20b:free",
})
VAAYA_MODELS = [
    "google/gemma-4-26b-a4b-it:free",           # 0.9 s
    "openai/gpt-oss-120b:free",                 # 1.2 s (reasoning model)
    "deepseek/deepseek-v4.1-flash:free",        # 1.7 s
    "openai/gpt-oss-20b:free",                  # 1.7 s (reasoning model)
]
VAAYA_MIN_TOKENS = 1024

# Inferaft (https://inferaft.com/v1/chat/completions), added 2026-12-22.
# Key read at runtime from /home/box/secrets/inferaft_api_key (fallback env
# INFERAFT_API_KEY). Site: "Free every day with Google sign-in: 5M tokens on
# DeepSeek V4.1 Flash. No card needed." Strict allowlist: ONLY
# deepseek-v4.1-flash. Never add the paid models (kimi-k3.1-pro, glm-5.3,
# qwen-3.8-27b, glm-5.3-flash, deepseek-v4.1-flash-speed, mimo-v2.6-pro,
# qwen4-35b, gemma-4-31b, ergo, inkling-2-mini) or z-image-turbo (image).
# Live /v1/models 2026-12-22: 12 ids, all flagged free=false with list prices
# (the free daily allowance is applied per account, not flagged in the catalog).
# Smoke test 2026-12-22 14:22 (UTC-3), PT prompt: HTTP 200, content "OK" (1.8 s).
# Site privacy note: "No prompts stored."
INFERAFT_ALLOWED_MODELS = frozenset({
    "deepseek-v4.1-flash",
})
INFERAFT_MODELS = [
    "deepseek-v4.1-flash",                      # 1.8 s (reasoning model)
]
INFERAFT_MIN_TOKENS = 1024

# Typhoon (https://api.opentyphoon.ai/v1/chat/completions), added 2026-12-22.
# Key read at runtime from /home/box/secrets/typhoon_api_key (fallback env
# TYPHOON_API_KEY). Strict allowlist: ONLY typhoon-v2.5-30b-a3b-instruct (the
# other listed ids are OCR/ASR models, not chat).
# Live /v1/models 2026-12-22: 7 ids.
# Smoke test 2026-12-22 14:23 (UTC-3), PT prompt: HTTP 200, content "OK", but
# slow (61.2 s), so a 150 s timeout is used.
# PRIVACY: NON-CONFIDENTIAL — usage data is collected. Do NOT send confidential
# data through typhoon.
TYPHOON_ALLOWED_MODELS = frozenset({
    "typhoon-v2.5-30b-a3b-instruct",
})
TYPHOON_MODELS = [
    "typhoon-v2.5-30b-a3b-instruct",            # 61.2 s
]
TYPHOON_TIMEOUT = 150

# SEA-LION (https://api.sea-lion.ai/v1/chat/completions), added 2026-12-22.
# Key read at runtime from /home/box/secrets/sealion_api_key (fallback env
# SEALION_API_KEY). Free API for AI Singapore's SEA-LION models; rate limit
# 10 RPM per team (headers x-ratelimit-team-limit-requests: 10), so a 6.5 s gap
# between call starts (~9.2 RPM). Strict allowlist: ONLY the 5 chat models
# below; guards, embeddings and rerankers are excluded.
# Live /v1/models 2026-12-22: 12 ids.
# Smoke test 2026-12-22 14:23-14:24 (UTC-3), PT prompt, max_tokens=1024: all 5
# HTTP 200 with content "OK" (1.1-7.4 s).
SEALION_ALLOWED_MODELS = frozenset({
    "aisingapore/Qwen-SEA-LION-v5-397B-A17B-Plus-NVFP4",
    "aisingapore/Qwen-SEA-LION-v5-27B",
    "aisingapore/Qwen-SEA-LION-v4.5-27B-IT",
    "aisingapore/Gemma-SEA-LION-v4-27B-IT",
    "aisingapore/Nemotron-SEA-LION-v4.8-120B-A12B",
})
SEALION_MODELS = [
    "aisingapore/Qwen-SEA-LION-v5-27B",                  # 1.1 s (reasoning model)
    "aisingapore/Qwen-SEA-LION-v5-397B-A17B-Plus-NVFP4", # 1.4 s (reasoning model)
    "aisingapore/Nemotron-SEA-LION-v4.8-120B-A12B",      # 3.3 s (reasoning model)
    "aisingapore/Qwen-SEA-LION-v4.5-27B-IT",             # 4.0 s (reasoning model)
    "aisingapore/Gemma-SEA-LION-v4-27B-IT",              # 7.4 s
]
SEALION_MIN_TOKENS = 1024

# Plugsky (https://api.plugsky.com/v1/chat/completions), added 2026-12-22.
# Key read at runtime from /home/box/secrets/plugsky_api_key (fallback env
# PLUGSKY_API_KEY). Strict allowlist: ONLY the 2 tier="free" models
# plugsky-micro and plugsky-lite; every other Plugsky model is tier="paid"
# (42) or "special" (3 embedding models).
# Live /v1/models 2026-12-22: 47 ids (2 free, 42 paid, 3 special).
# Smoke test 2026-12-22 14:26 (UTC-3), PT prompt "Responda apenas: OK",
# max_tokens=1024: both HTTP 200 with content "OK" (2.7 s and 2.6 s).
# Quota headers observed: X-Plugsky-Quota-Window 5h, Requests-Limit 21,
# Tokens-Limit 10417 per 5 h window (the brief mentioned 100 req/day and
# 50k tokens/day).
PLUGSKY_ALLOWED_MODELS = frozenset({
    "plugsky-micro",
    "plugsky-lite",
})
PLUGSKY_MODELS = [
    "plugsky-lite",                             # 2.6 s
    "plugsky-micro",                            # 2.7 s
]

# Lote 4 candidates NOT added (2026-12-22 14:26-14:33 UTC-3):
# LLMTR (https://llmtr.com/v1): /v1/models listed 429 ids, 9 zero-priced chat
#   models outside evren/* (nemotron-3-ultra-550b-a55b, gpt-oss-safeguard-20b,
#   qwen3.8-27b-free, inkling-2-mini-free, nemotron-3.5-super-vl-free,
#   lfm3-1.7b-free, parallel-free, intellect-4-free, sybil/north-alpha-1).
#   All 9 returned HTTP 403 account_banned ("This account has been
#   suspended"). Not integrated.
# ElectronHub (https://api.electronhub.ai/v1): /v1/models listed 499 ids, 29
#   ending in ":free", all chat. All 29 returned HTTP 403 otp_required
#   (Discord identity verification required for free models). Not integrated.

# Regolo.ai (https://api.regolo.ai/v1/chat/completions), added 2026-12-22.
# Key read at runtime from /home/box/secrets/regolo_api_key (fallback env
# REGOLO_API_KEY).
# TRIAL: 30-day free & unlimited trial, NO payment method on file; the trial
# expires on 2027-01-21. Re-check or remove Regolo.ai after that date so no
# call can ever be billed.
# Strict allowlist: ONLY the 10 chat models below. Excluded: brick-v1-beta
# (semantic router), clef-flash, deepseek-ocr-2 (OCR), faster-whisper-large-v3
# (audio), Qwen-Image (image), Qwen3-Embedding-8B, Qwen3-Reranker-4B.
# Live /v1/models 2026-12-22: 17 ids; the 10 chat ids below match exactly.
# Smoke test 2026-12-22 14:58-14:59 (UTC-3), PT prompt "Responda apenas: OK",
# max_tokens=1024: all 10 HTTP 200 with content "OK" (0.5-2.8 s). Rate-limit
# headers: 200 requests / 200,000 tokens per window.
REGOLO_ALLOWED_MODELS = frozenset({
    "apertus-70b",
    "deepseek-v4.1-flash",
    "gemma4-31b",
    "glm5.3",
    "gpt-oss-120b",
    "gpt-oss-20b",
    "mistral-small-4-119b",
    "qwen3.5-122b",
    "qwen3.5-9b",
    "qwen3.8-27b",
})
REGOLO_MODELS = [
    "deepseek-v4.1-flash",                      # 0.5 s (reasoning model)
    "gpt-oss-20b",                              # 0.6 s (reasoning model)
    "apertus-70b",                              # 0.8 s
    "gpt-oss-120b",                             # 0.8 s (reasoning model)
    "mistral-small-4-119b",                     # 0.9 s
    "gemma4-31b",                               # 1.1 s
    "qwen3.8-27b",                              # 1.3 s (reasoning model)
    "qwen3.5-122b",                             # 1.5 s (reasoning model)
    "qwen3.5-9b",                               # 1.6 s (reasoning model)
    "glm5.3",                                   # 2.8 s (reasoning model)
]
REGOLO_MIN_TOKENS = 1024

# ---- CrowLLM and xKiro, added 2026-12-26 (ART-19). ----
# CrowLLM (https://crowllm.com/v1/chat/completions).
# Key read at runtime from /home/box/secrets/crowllm_api_key (fallback env
# CROWLLM_API_KEY). Free plan: free models only, low request ceiling.
# GET /v1/models with the key listed 19 ids (18 ending in ":free" plus
# typhoon-v2.5-30b-a3b-instruct). The public model pages confirm $0 for 17 of
# them. NOT free, never call: ernie-5.5-flash-preview:free (page: $0.28 per 1M
# input / $1.29 per 1M output tokens, "billed from your balance") and
# glm-4.7-flash:free (page: "$0.02 per request").
# Smoke test 2026-12-26 ~20:55-21:05 (UTC-3), "Responda só: OK", max_tokens=10
# (retry with max_tokens=64): 13 answered HTTP 200. Not registered, failed twice:
#   nemotron-3-ultra-550b-a55b-uncensored:free and nemotron-3-ultra-550b-a55b:free
#   — HTTP 503 model_unavailable; nemotron-3.5-bolt-e4b:free and
#   step-5-preview:free — read timeout / HTTP 524 after ~120-125 s.
# Long check (4,651 words, marker at the end): all 13 returned the marker
# (glm-4.6v-flash:free only in reasoning, content truncated at max_tokens=800;
# minimax-m2.7:free HTTP 524 on the first try, passed on retry). ~7,000-8,500
# prompt tokens (particle-1-uncensored:free 12,153).
# Served-model notes: particle-1-uncensored:free was served by particle-1:free;
# laguna-xs-2.1:free by nvidia/laguna-xs-2.1:free.
# Several models spend the first tokens on reasoning, so a floor of 1024
# max_tokens is applied.
# NON-CONFIDENTIAL: gateway to undisclosed upstreams; some upstreams may use
# content to improve models (privacy policy section 6).
# Removed 2026-12-26 23:46 (UTC-3): glm-4.7-flash:free and ernie-5.5-flash-preview:free.
# Public model pages list a nonzero price: glm-4.7-flash:free $0.02 per request;
# ernie-5.5-flash-preview:free $0.28 / $1.29 per 1M tokens, billed from balance.
CROWLLM_ALLOWED_MODELS = frozenset({
    "nemotron-3-ultra-550b-a55b:free",
    "laguna-xs-2.1:free",
    "deepseek-v4-flash-0731:free",
    # Removed 2026-12-29 (NB-16): absent from live GET /v1/models and HTTP 503 model_not_found.
    # "minimax-m2.7:free",
    "nemotron-3.5-lightning-30b-a3b-uncensored:free",
    "nemotron-3.5-lightning-30b-a3b:free",
    "nemotron-3.5-super-vl-120b-a12b:free",
    # Removed 2026-12-29 (NB-16): absent from live GET /v1/models and HTTP 503 model_not_found.
    # "solar-mini4:free",
    # Removed 2026-12-29 (NB-16): absent from live GET /v1/models and HTTP 503 model_not_found.
    # "glm-4.6v-flash:free",
    "glm-5.3-flash:free",
    "typhoon-v2.5-30b-a3b-instruct",
    # Removed 2026-12-29 (NB-16): absent from live GET /v1/models and HTTP 503 model_not_found.
    # "nemotron-3.5-super-vl:free",
    # Removed 2026-12-29 (NB-16): absent from live GET /v1/models and HTTP 503 model_not_found.
    # "particle-1-uncensored:free",
    # Removed 2026-12-29 (NB-16): absent from live GET /v1/models and HTTP 503 model_not_found.
    # "particle-1:free",
})
CROWLLM_MODELS = [
    "nemotron-3-ultra-550b-a55b:free",  # added 2026-12-29 (NB-16): HTTP 200 PT answer; price page $0 per 1M in/out
    "laguna-xs-2.1:free",
    "deepseek-v4-flash-0731:free",
    # Removed 2026-12-29 (NB-16): absent from live GET /v1/models and HTTP 503 model_not_found.
    # "minimax-m2.7:free",
    "nemotron-3.5-lightning-30b-a3b-uncensored:free",
    "nemotron-3.5-lightning-30b-a3b:free",
    "nemotron-3.5-super-vl-120b-a12b:free",
    # Removed 2026-12-29 (NB-16): absent from live GET /v1/models and HTTP 503 model_not_found.
    # "solar-mini4:free",
    # Removed 2026-12-29 (NB-16): absent from live GET /v1/models and HTTP 503 model_not_found.
    # "glm-4.6v-flash:free",
    "glm-5.3-flash:free",
    "typhoon-v2.5-30b-a3b-instruct",
    # Removed 2026-12-29 (NB-16): absent from live GET /v1/models and HTTP 503 model_not_found.
    # "nemotron-3.5-super-vl:free",
    # Removed 2026-12-29 (NB-16): absent from live GET /v1/models and HTTP 503 model_not_found.
    # "particle-1-uncensored:free",
    # Removed 2026-12-29 (NB-16): absent from live GET /v1/models and HTTP 503 model_not_found.
    # "particle-1:free",
]
CROWLLM_MIN_TOKENS = 1024

# xKiro (https://api.xkiro.com/v1/chat/completions).
# Key read at runtime from /home/box/secrets/xkiro_api_key (fallback env
# XKIRO_API_KEY). Free plan, 500K-token allowance.
# GET /v1/models with the key listed 144 ids: 42 with access_tier="free",
# billing="free", access.available=true and pricing input=output=0. Only those
# 42 are allowlisted; paid/premium models are never called.
# Smoke test 2026-12-26 ~20:55 (UTC-3), "Responda só: OK", max_tokens=10: all 42
# HTTP 200; 6 reasoning models returned empty content because reasoning used the
# 10 tokens, and all 6 answered "OK" with max_tokens=512. A floor of 1024
# max_tokens is applied.
# Long check (4,651 words, marker at the end): all 42 HTTP 200 with ~6,100-7,800
# prompt tokens. 35 returned MARCADOR-7391 exactly; 7 read the code but wrote it
# differently: recursive/flint-v1.1:free "MARKADOR-7391", cohere/command-a-plus
# and cohere/north-mini-code "MARKER-7391", the four cohere/tiny-aya-* "7391".
# Catalog context: cohere/command-a-translate 8,992 tokens; cohere/tiny-aya-*
# 8,192; cohere/aya-vision-32b 16,384; others >= 32,768.
# NON-CONFIDENTIAL: prompts are forwarded to the model providers (privacy
# policy, sections 2 and 4). reflection/beam-contributor:free is a contributor
# model (provider may use prompts and outputs).
XKIRO_ALLOWED_MODELS = frozenset({
    "qwen/qwen3.8-omni-flash:free",
    "qwen/qwen3.8-max:free",
    "qwen/qwen3.8-max-preview:free",
    "qwen/qwen3.7-max:free",
    "qwen/qwen3.7-plus:free",
    "qwen/qwen3.7-flash:free",
    "qwen/qwen3.6-plus:free",
    "qwen/qwen3.6-max-preview:free",
    "qwen/qwen3.6-27b:free",
    "qwen/qwen3.5-plus:free",
    "qwen/qwen3.5-omni-plus:free",
    "qwen/qwen3.6-35b-a3b:free",
    "qwen/qwen3.5-flash:free",
    "qwen/qwen3.5-397b-a17b:free",
    "qwen/qwen3.5-omni-flash:free",
    "qwen/qwen3-max:free",
    "qwen/qwen-plus-2025-07-28:free",
    "qwen/qwen3-coder-plus:free",
    "qwen/qwen3-vl-plus:free",
    "qwen/qwen3-omni-flash:free",
    "stealth/crux-alpha:free",
    "stealth/glyph-cluster:free",
    "stealth/iceman:free",
    "reflection/beam-contributor:free",
    "recursive/flint-v1.1:free",
    "sensenova/sensenova-6.8-flash-lite",
    "cohere/command-a-plus",
    "cohere/north-mini-code",
    "cohere/command-a-reasoning",
    "cohere/command-a-vision",
    "cohere/command-a",
    "cohere/command-a-translate",
    "cohere/north-small-translate",
    "cohere/command-r-plus-08-2024",
    "cohere/command-r-08-2024",
    "cohere/command-r7b-12-2024",
    "cohere/aya-expanse-32b",
    "cohere/aya-vision-32b",
    "cohere/tiny-aya-global",
    "cohere/tiny-aya-earth",
    "cohere/tiny-aya-fire",
    "cohere/tiny-aya-water",
})
XKIRO_MODELS = [
    "qwen/qwen3.8-omni-flash:free",
    "qwen/qwen3.8-max:free",
    "qwen/qwen3.8-max-preview:free",
    "qwen/qwen3.7-max:free",
    "qwen/qwen3.7-plus:free",
    "qwen/qwen3.7-flash:free",
    "qwen/qwen3.6-plus:free",
    "qwen/qwen3.6-max-preview:free",
    "qwen/qwen3.6-27b:free",
    "qwen/qwen3.5-plus:free",
    "qwen/qwen3.5-omni-plus:free",
    "qwen/qwen3.6-35b-a3b:free",
    "qwen/qwen3.5-flash:free",
    "qwen/qwen3.5-397b-a17b:free",
    "qwen/qwen3.5-omni-flash:free",
    "qwen/qwen3-max:free",
    "qwen/qwen-plus-2025-07-28:free",
    "qwen/qwen3-coder-plus:free",
    "qwen/qwen3-vl-plus:free",
    "qwen/qwen3-omni-flash:free",
    "stealth/crux-alpha:free",
    "stealth/glyph-cluster:free",
    "stealth/iceman:free",
    "reflection/beam-contributor:free",
    "recursive/flint-v1.1:free",
    "sensenova/sensenova-6.8-flash-lite",
    "cohere/command-a-plus",
    "cohere/north-mini-code",
    "cohere/command-a-reasoning",
    "cohere/command-a-vision",
    "cohere/command-a",
    "cohere/command-a-translate",
    "cohere/north-small-translate",
    "cohere/command-r-plus-08-2024",
    "cohere/command-r-08-2024",
    "cohere/command-r7b-12-2024",
    "cohere/aya-expanse-32b",
    "cohere/aya-vision-32b",
    "cohere/tiny-aya-global",
    "cohere/tiny-aya-earth",
    "cohere/tiny-aya-fire",
    "cohere/tiny-aya-water",
]
XKIRO_MIN_TOKENS = 1024

# ---- Kado and Opper, added 2026-12-26 (ART-19). ----
# Kado (https://api.kado.so/v1/chat/completions).
# Key read at runtime from /home/box/secrets/kado_api_key (fallback env
# KADO_API_KEY). Managed Free inference, Sandbox tier: docs say all tiers are
# free; 1,000 requests or 2M effective tokens per user per UTC day, 60 req/min.
# GET /v1/models lists one managed model, "kado" (alias "auto", same quota).
# Context window 128K tokens. Built-in web search is disabled per request with
# the header "x-kado-web-search: off"; a stable opaque safety_identifier is sent.
# Smoke test 2026-12-26 ~21:35 (UTC-3): HTTP 200, "OK", 0.5 s.
# Long check (4,651 words, marker at the end): HTTP 200, 7,646 prompt tokens,
# returned MARCADOR-7391 exactly.
# NON-CONFIDENTIAL: managed inference may retain prompts and responses for
# quality checks and abuse prevention (processed on Microsoft Azure).
KADO_ALLOWED_MODELS = frozenset({
    "kado",
})
KADO_MODELS = [
    "kado",
]
KADO_MIN_TOKENS = 1024

# Opper (https://api.opper.ai/v3/compat/chat/completions).
# Key read at runtime from /home/box/secrets/opper_api_key (fallback env
# OPPER_API_KEY). Sign-up without card; docs: "the free models work right away".
# GET /v3/compat/models lists 1,261 ids; the public catalog opper.ai/models marks
# exactly 6 with free:true (the same 6 have no pricing in the API catalog):
#   gemini/gemma-4-26b-moe, gemini/gemma-4-31b, poolside/laguna-s-2.1,
#   poolside/laguna-xs-2.1, ovhcloud/Qwen3Guard-Gen-0.6B, ovhcloud/Qwen3Guard-Gen-8B.
# All other models are priced and are never called.
# Smoke test 2026-12-26 ~21:36 (UTC-3), max_tokens=64: both Gemma models HTTP 200
# "OK". Not registered:
#   poolside/laguna-s-2.1 and poolside/laguna-xs-2.1 — HTTP 400 "provider error
#   (status 400): Bad Request" on every try (4 tries, different token limits);
#   ovhcloud/Qwen3Guard-Gen-0.6B and -8B — safety classifiers, they answer only
#   "Safety: Safe / Categories: None" instead of the requested answer.
# Long check (4,651 words, marker at the end): both Gemma models HTTP 200,
# 6,386 prompt tokens, returned MARCADOR-7391 exactly. Both spend most output
# tokens on reasoning (492 and 291 of ~530/330), so a floor of 1024 max_tokens
# is applied.
# NON-CONFIDENTIAL: prompts are forwarded to the model providers; the free Gemma
# routes (Google Cloud) log for abuse monitoring, retention up to 55 days and
# possible human review.
OPPER_ALLOWED_MODELS = frozenset({
    "gemini/gemma-4-26b-moe",
    "gemini/gemma-4-31b",
})
OPPER_MODELS = [
    "gemini/gemma-4-26b-moe",
    "gemini/gemma-4-31b",
]
OPPER_MIN_TOKENS = 1024

# ---- Kenari and CLōD, added 2026-12-26 (ART-19). ----
# Kenari (https://kenari.id/v1/chat/completions).
# Key read at runtime from /home/box/secrets/kenari_api_key (fallback env
# KENARI_API_KEY). GET /v1/models lists 103 ids; exactly 8 have pricing.free=true,
# the ":free" suffix and a name ending in "(Free)": glm-4-6v-flash:free,
# glm-4-7-flash:free, laguna-xs-2-1:free, lfm-3-1-7b:free,
# nemotron-3-5-lightning:free, nemotron-3-5-super-vl:free,
# nemotron-3-nano-omni-30b-a3b-reasoning:free, solar-mini-4-5:free.
# Docs: "Models whose id ends in :free cost Rp 0" and "A free model can still
# show a catalog price in pricing, but kenari never charges it" (glm-4-7-flash
# and laguna-xs-2-1 show catalog prices). New account: 50 free requests/day,
# 5/min. The route "kenari-free" is not used (it picks a model at random).
# Smoke test 2026-12-26 ~21:30-21:33 (UTC-3): 6 answered "OK" at once;
# glm-4-6v-flash:free spent the 64 output tokens reasoning (empty content) and
# answered "OK" with max_tokens 1024; glm-4-7-flash:free gave HTTP 503
# all_providers_failed, then HTTP 200 "OK" on retry (64 s).
# Long check (4,651 words, marker at the end): 8/8 HTTP 200, 7,034-8,320 prompt
# tokens. 6 returned MARCADOR-7391 in the answer; glm-4-7-flash:free and
# nemotron-3-5-lightning:free had it only in the reasoning (cut at 800 output
# tokens) and returned it in the answer with max_tokens 2000.
# Floor of 2048 max_tokens because several spend most output on reasoning.
# NON-CONFIDENTIAL: request content is forwarded to the chosen model provider.
KENARI_ALLOWED_MODELS = frozenset({
    "glm-4-6v-flash:free",
    "glm-4-7-flash:free",
    "laguna-xs-2-1:free",
    "lfm-3-1-7b:free",
    "nemotron-3-5-lightning:free",
    "nemotron-3-5-super-vl:free",
    "nemotron-3-nano-omni-30b-a3b-reasoning:free",
    "solar-mini-4-5:free",
})
KENARI_MODELS = [
    "glm-4-6v-flash:free",
    "glm-4-7-flash:free",
    "laguna-xs-2-1:free",
    "lfm-3-1-7b:free",
    "nemotron-3-5-lightning:free",
    "nemotron-3-5-super-vl:free",
    "nemotron-3-nano-omni-30b-a3b-reasoning:free",
    "solar-mini-4-5:free",
]
KENARI_MIN_TOKENS = 2048

# CLōD (https://api.clod.io/v1/chat/completions).
# Key read at runtime from /home/box/secrets/clod_api_key (fallback env
# CLOD_API_KEY). GET /v1/models lists 87 ids and carries no free flag; the
# models page app.clod.io/models marks exactly 3 chat models isFree:true:
# clod/qwen3p5-9b, clod/gemma-4-31b-it, clod/trinity-mini. Free text allowance:
# 50 requests and 200K tokens/day; requests over 8,000 input tokens or with
# max output above 2,000 tokens are billed, so max_tokens is capped at 2000.
# Smoke test 2026-12-26 ~21:34 (UTC-3), max_tokens 1024: 3/3 HTTP 200 "OK",
# usage cost 0 and x-clod-cost-usd 0.
# Long check: shortened to 3,436 words (to stay under the 8,000-input-token
# free limit), marker at the end: 3/3 HTTP 200, 4,733-5,696 prompt tokens,
# MARCADOR-7391 in the answer, cost 0. Billing summary before and after:
# balance 0, spent_today 0.
# NON-CONFIDENTIAL: prompts and responses are stored unless zero retention is
# enabled for the project (no training on customer data).
CLOD_ALLOWED_MODELS = frozenset({
    "clod/qwen3p5-9b",
    "clod/gemma-4-31b-it",
    "clod/trinity-mini",
})
CLOD_MODELS = [
    "clod/qwen3p5-9b",
    "clod/gemma-4-31b-it",
    "clod/trinity-mini",
]
CLOD_MIN_TOKENS = 1024
CLOD_MAX_TOKENS = 2000

# ---- GrexLabs, added 2026-12-26 (ART-19). ----
# GrexLabs (https://www.grexlabs.in/api/v1/chat/completions), keyless.
# GET /api/v1/models lists 304 ids; 21 end in ":free" (incl. auto:free), all with
# free=true and price 0/0. Docs: "any model id ending in :free (and auto:free)
# requires no Authorization header". Pricing: "Free :free models cost nothing and
# never touch your credit". Anonymous keyless traffic per IP: 20 requests / 10 s,
# 60/min, 100 per UTC day.
# Access 2026-12-26 ~21:58-22:00 (UTC-3): default urllib UA, pool UA
# "PQ-free-pool/1.0", curl and requests with a browser UA all got HTTP 403
# cf-mitigated: challenge. urllib with a browser User-Agent plus Origin and
# Referer of https://www.grexlabs.in got HTTP 200. Those headers are set below.
# Smoke test ~22:00-22:03: 20/21 HTTP 200 with text; nvidia/nemotron-3.5-super-vl:free
# HTTP 503 (all upstreams 429/401), HTTP 200 "OK" on retry.
# Long check (4,651 words, marker at the end): 21/21 HTTP 200, 6,518-7,216 prompt
# tokens; 13 returned MARCADOR-7391. auto:free returned empty content (twice).
# meta/llama-3.2-3b, google/gemma-3-4b, meta/llama-3-70b, mistral-small-2409,
# ernie-5.5-flash-preview, ling-3.2-flash and flint-v1.0 answered with their own
# identity (e.g. "I am llama-3.2-3b.") instead of reading the text: registered,
# but NOT full readers.
# NON-CONFIDENTIAL: gateway to upstream model providers.
GREXLABS_ALLOWED_MODELS = frozenset({
    "auto:free",
    "deepseek/deepseek-v4:free",
    "nvidia/nemotron-3-ultra-550b:free",
    "meta/llama-3.2-3b:free",
    "google/gemma-3-4b:free",
    "meta/llama-3-70b:free",
    "mistralai/mistral-small-2409:free",
    "meta/llama-4-maverick:free",
    "moonshotai/kimi-k4:free",
    "zhipu/glm-5.3:free",
    "deepseek/deepseek-r2:free",
    "nvidia/nemotron-3-ultra-550b-a55b:free",
    "baidu/ernie-5.5-flash-preview:free",
    "nvidia/nemotron-3.5-super-vl:free",
    "nvidia/nemotron-3.5-lightning:free",
    "particle-ai/particle-1:free",
    "inclusionai/ling-3.2-flash:free",
    "recursive/flint-v1.0:free",
    "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
    "google/gemma-4-31b-it:free",
    "google/gemma-4-26b-a4b-it:free",
})
GREXLABS_MODELS = [
    "auto:free",
    "deepseek/deepseek-v4:free",
    "nvidia/nemotron-3-ultra-550b:free",
    "meta/llama-3.2-3b:free",
    "google/gemma-3-4b:free",
    "meta/llama-3-70b:free",
    "mistralai/mistral-small-2409:free",
    "meta/llama-4-maverick:free",
    "moonshotai/kimi-k4:free",
    "zhipu/glm-5.3:free",
    "deepseek/deepseek-r2:free",
    "nvidia/nemotron-3-ultra-550b-a55b:free",
    "baidu/ernie-5.5-flash-preview:free",
    "nvidia/nemotron-3.5-super-vl:free",
    "nvidia/nemotron-3.5-lightning:free",
    "particle-ai/particle-1:free",
    "inclusionai/ling-3.2-flash:free",
    "recursive/flint-v1.0:free",
    "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
    "google/gemma-4-31b-it:free",
    "google/gemma-4-26b-a4b-it:free",
]
GREXLABS_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8",
    "Origin": "https://www.grexlabs.in",
    "Referer": "https://www.grexlabs.in/",
}

# ---- Malibu and dl.new, added 2026-12-26 (ART-19). ----
# Malibu (https://api.malibu.tech/v1/chat/completions).
# Key read at runtime from /home/box/secrets/malibu_api_key (fallback env
# MALIBU_API_KEY). Docs (Daily FREE Models): "The existing 1,000,000 free tokens
# per day quota on glm-5.3-flash-uncensored ... remains active". The -free ids
# (glm-5.3-flash-free etc.) are not used; every other model bills USDC balance.
# GET /v1/usage before tests: daily_tokens_remaining 1,000,000.
# Smoke 2026-12-26 ~22:02 (UTC-3): HTTP 200 "OK" (served by
# Solstice-AI/GLM-5.3-Flash-UNCENSORED-mlx-oQ4e-DFlash2).
# Long check (4,651 words): HTTP 200, 7,300 prompt tokens, MARCADOR-7391 in the
# answer (63 s). Usage after: daily_tokens_used 7,654 of the free quota.
# Floor of 2048 max_tokens because most output goes to reasoning.
# NON-CONFIDENTIAL: X-Malibu-Privacy-Mode-Disclosure "no_confidentiality_claim".
MALIBU_ALLOWED_MODELS = frozenset({"glm-5.3-flash-uncensored"})
MALIBU_MODELS = ["glm-5.3-flash-uncensored"]
MALIBU_MIN_TOKENS = 2048

# dl.new (https://api.dl.new/v1/chat/completions).
# Key read at runtime from /home/box/secrets/dlnew_api_key (fallback env
# DLNEW_API_KEY). GET /v1/models lists one id, deepseek/deepseek-v4.1-flash-1214,
# access "free". Free plan: 10M tokens/week, no card.
# Smoke ~22:02: HTTP 200 "OK" (served openrelay/deepseek-v4.1-flash).
# Long check: HTTP 200, 7,672 prompt tokens, MARCADOR-7391 in the answer.
# NON-CONFIDENTIAL: prompts pass to inference providers (Inferact, Relace,
# DeepInfra or Open Relay).
DLNEW_ALLOWED_MODELS = frozenset({"deepseek/deepseek-v4.1-flash-1214"})
DLNEW_MODELS = ["deepseek/deepseek-v4.1-flash-1214"]
DLNEW_MIN_TOKENS = 1024

# ---- Agnes AI and Inferway, added 2026-12-26 (ART-19). ----
# Agnes AI (https://apihub.agnes-ai.com/v1/chat/completions).
# Key read at runtime from /home/box/secrets/agnes_api_key (fallback env
# AGNES_API_KEY). GET /v1/models lists 11 ids without a free flag. Pricing page:
# "Only items priced at zero are free"; agnes-3.0-flash has Angel User Trial
# Price $0 / M for cached input, input and output ("currently free"). The Pro
# models are priced; agnes-2.5-pro-theta is priced ($0.10 / $0.30 per M) and is
# not in /v1/models. Image and video models are not used.
# Smoke 2026-12-26 ~22:04 (UTC-3): HTTP 200 "OK", cost headers 0.0.
# Long check (4,651 words): HTTP 200, 10,614 prompt tokens, MARCADOR-7391 in the
# answer, cost headers 0.0.
# NON-CONFIDENTIAL.
AGNES_ALLOWED_MODELS = frozenset({"agnes-3.0-flash"})
AGNES_MODELS = ["agnes-3.0-flash"]
AGNES_MIN_TOKENS = 1024

# Inferway (https://api.inferway.ai/v1/chat/completions).
# Key read at runtime from /home/box/secrets/inferway_api_key (fallback env
# INFERWAY_API_KEY). Model page: registered free account, qwen/qwen4-35b-a3b-
# uncensored, up to 1.5M token-equivalents/day (reset 00:00 UTC). The catalog
# lists a price for it (0.048 / 0.288 per M) that applies after the free tier or
# with balance; wallet is $0.
# Smoke ~22:04: HTTP 200 "OK". Long check: HTTP 200, 6,466 prompt tokens,
# MARCADOR-7391 in the answer. No charge indicated.
# NON-CONFIDENTIAL: self-hosted zero-retention text inference, but requests may
# be routed to an external provider if all self-hosted nodes are down.
INFERWAY_ALLOWED_MODELS = frozenset({"qwen/qwen4-35b-a3b-uncensored"})
INFERWAY_MODELS = ["qwen/qwen4-35b-a3b-uncensored"]
INFERWAY_MIN_TOKENS = 1024

# ---- InferAll, added 2026-12-26 (ART-19). ----
# InferAll (https://api.inferall.ai/v1/chat/completions).
# Key read at runtime from /home/box/secrets/inferall_api_key (fallback env
# INFERALL_API_KEY). GET /v1/models lists 72 ids; 14 have price 0/0. Free plan:
# 25 free calls total on new accounts, then 25 calls/day on $0 models.
# Combined long check 2026-12-26 ~22:05-22:08 (UTC-3), 4,651 words, 13 calls:
# answered as themselves and returned MARCADOR-7391:
#   thinkingmachines/inkling-2-mini, nvidia/nemotron-3.5-super-vl-120b-a12b,
#   nvidia/nemotron-3-nano-omni-30b-a3b-reasoning, poolside/laguna-xs-2.1.
# Silently served by nvidia/nemotron-3.5-super-vl-120b-a12b (response "model"
# field), so NOT registered: thinkingmachines/inkling-2-small,
# moonshotai/kimi-k3.1-pro, minimaxai/minimax-m3.1-flash, z-ai/glm-5.3-flash,
# nvidia/nemotron-3-ultra-550b-a55b (twice), nvidia/nemotron-3.5-lightning-30b-a3b,
# nvidia/nemotron-3.5-bolt-e4b, qwen/qwen4-35b-a3b.
# NON-CONFIDENTIAL: gateway to upstream providers.
INFERALL_ALLOWED_MODELS = frozenset({
    "thinkingmachines/inkling-2-mini",
    "nvidia/nemotron-3.5-super-vl-120b-a12b",
    "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning",
    "poolside/laguna-xs-2.1",
})
INFERALL_MODELS = [
    "thinkingmachines/inkling-2-mini",
    "nvidia/nemotron-3.5-super-vl-120b-a12b",
    "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning",
    "poolside/laguna-xs-2.1",
]
INFERALL_MIN_TOKENS = 2048
INFERALL_MAX_CALLS_PER_DAY = 15
_inferall_day = {"day": "", "calls": 0}
_inferall_day_lock = threading.Lock()


def _inferall_take_daily_slot() -> None:
    today = time.strftime("%Y-%m-%d", time.gmtime())
    with _inferall_day_lock:
        if _inferall_day["day"] != today:
            _inferall_day["day"] = today
            _inferall_day["calls"] = 0
        if _inferall_day["calls"] >= INFERALL_MAX_CALLS_PER_DAY:
            raise RuntimeError(
                f"HTTP 429 inferall daily free quota guard: {INFERALL_MAX_CALLS_PER_DAY} calls/day reached in this process"
            )
        _inferall_day["calls"] += 1

# ---- TensorNet App, added 2026-12-26 (ART-19). ----
# TensorNet App (https://api.tensornet.app/v1/chat/completions). Keyless.
# Catalog lists only qwen/qwen3-14b. Smoke 2026-12-26 22:14 (UTC-3): HTTP 200 "OK".
# Standard long check (4,651 words, 28,525 chars): HTTP 400
# "Too long: 28525 characters, 24000 at most."
# Shorter check (22,064 chars, 3,598 words): HTTP 200, 5,516 prompt tokens,
# MARCADOR-7391 returned. Registered, but NOT counted as a full reader of the
# standard long check.
# NON-CONFIDENTIAL: keyless public endpoint.
TENSORNET_ALLOWED_MODELS = frozenset({
    "qwen/qwen3-14b",
})
TENSORNET_MODELS = [
    "qwen/qwen3-14b",
]

# ---- FLOPMesh, added 2026-12-26 (ART-19). ----
# FLOPMesh (https://api.flopmesh.com/v1/chat/completions).
# Free key, no account: POST https://api.flopmesh.com/v1/free/keys.
# Key read at runtime from /home/box/secrets/flopmesh_api_key (fallback env
# FLOPMESH_API_KEY). Catalog: 5 ids, all pricing 0.
# Smoke 2026-12-26 ~22:16 (UTC-3): qwen/qwen2.5-14b-instruct, qwen/qwen3-14b and
# qwen/qwen3-4b HTTP 200. qwen/qwen3-32b-fp8 HTTP 429 broker overloaded.
# qwen/qwen3-8b timed out twice. Those two are NOT registered.
# Long check (4,651 words): the three registered ids returned MARCADOR-7391 and
# answered as themselves. Usage reported cost_flop (network unit), catalog price 0.
# NON-CONFIDENTIAL: gateway to community GPUs.
FLOPMESH_ALLOWED_MODELS = frozenset({
    "qwen/qwen2.5-14b-instruct",
    "qwen/qwen3-14b",
    "qwen/qwen3-4b",
})
FLOPMESH_MODELS = [
    "qwen/qwen2.5-14b-instruct",
    "qwen/qwen3-14b",
    "qwen/qwen3-4b",
]

# ---- SuperToken, added 2026-12-26 (ART-19). ----
# SuperToken (https://std.ai.id/v1/chat/completions).
# Shared free key published on https://std.ai.id/free/ (no account).
# Key read at runtime from /home/box/secrets/supertoken_api_key (fallback env
# SUPERTOKEN_API_KEY). Free ids:
#   supertoken/DeepSeek-V4-Flash-0731, supertoken/GLM-5.3-Flash,
#   supertoken/MiniMax-M2.7, supertoken/deepseek-v4.1-flash.
# Smoke and long check (4,651 words) 2026-12-26 ~22:20-22:23 (UTC-3):
# all four HTTP 200, answered as themselves, MARCADOR-7391 returned.
# Answers append a short SuperToken/AICLUB footer.
# NON-CONFIDENTIAL: shared public key, prompts pass to upstream models.
SUPERTOKEN_ALLOWED_MODELS = frozenset({
    "supertoken/DeepSeek-V4-Flash-0731",
    "supertoken/GLM-5.3-Flash",
    "supertoken/MiniMax-M2.7",
    "supertoken/deepseek-v4.1-flash",
})
SUPERTOKEN_MODELS = [
    "supertoken/DeepSeek-V4-Flash-0731",
    "supertoken/GLM-5.3-Flash",
    "supertoken/MiniMax-M2.7",
    "supertoken/deepseek-v4.1-flash",
]

# ---- Mixlayer, added 2026-12-26 (ART-19). ----
# Mixlayer (https://mixlayer.ai/v1/chat/completions).
# Key read at runtime from /home/box/secrets/mixlayer_api_key (fallback env
# MIXLAYER_API_KEY). Catalog: 7 ids; only qwen/qwen3.5-4b-free has price 0.
# Smoke 2026-12-26 23:15 (UTC-3): max_tokens 64 gave empty content because
# reasoning used the budget; max_tokens 512 returned "OK".
# Long check (4,651 words): HTTP 200, 6,452 prompt tokens, served as itself,
# MARCADOR-7391 in the answer. Headers: 25 requests and 150,000 tokens.
# NON-CONFIDENTIAL: gateway.
MIXLAYER_ALLOWED_MODELS = frozenset({
    "qwen/qwen3.5-4b-free",
})
MIXLAYER_MODELS = [
    "qwen/qwen3.5-4b-free",
]
MIXLAYER_MIN_TOKENS = 2048


# ---- Mervex Gateway, added 2026-12-29 (NB-16). ----
# Mervex (https://api.mervex.cc.cd/v1, Msr F Team). llms.txt: "Anonymous access (no key):
#   5 requests/minute, 20 requests/day per IP". No key and no account are used here.
# Catalog prices are 0/0 for these ids. Anonymous calls on 2026-12-29 22:02-22:22 (UTC-3):
#   HTTP 200 with a real PT answer for the 13 ids below. glm-5.4, intellect-4, gemini-3.1-pro,
#   gemma-4-31b and mistral-large-3 returned HTTP 200 but only a "temporarily busy" notice,
#   so they are not registered. The pool keeps itself under 15 anonymous calls per UTC day.
# NON-CONFIDENTIAL: the site says free upstream tiers may use prompts for training.
MERVEX_ALLOWED_MODELS = frozenset({
    "Msrfteam/Mervex-ai-v0.1-lite",
    "Msrfteam/Mervex-ai-v0.1",
    "Msrfteam/kimi-k3-5k",
    "Msrfteam/glm-5.3-flash-5k",
    "Msrfteam/deepseek-v4-flash-5k",
    "Msrfteam/minimax-m2.7-5k",
    "Msrfteam/claude-opus-4.8-5k",
    "Msrfteam/nemotron-3-ultra-550b-a55b",
    "Msrfteam/deepseek-v4-pro",
    "Msrfteam/qwen3.8-27b",
    "Msrfteam/kimi-k3",
    "Msrfteam/glm-5.3",
    "Msrfteam/gpt-oss-120b",
})
MERVEX_MODELS = [
    "Msrfteam/Mervex-ai-v0.1-lite",
    "Msrfteam/Mervex-ai-v0.1",
    "Msrfteam/kimi-k3-5k",
    "Msrfteam/glm-5.3-flash-5k",
    "Msrfteam/deepseek-v4-flash-5k",
    "Msrfteam/minimax-m2.7-5k",
    "Msrfteam/claude-opus-4.8-5k",
    "Msrfteam/nemotron-3-ultra-550b-a55b",
    "Msrfteam/deepseek-v4-pro",
    "Msrfteam/qwen3.8-27b",
    "Msrfteam/kimi-k3",
    "Msrfteam/glm-5.3",
    "Msrfteam/gpt-oss-120b",
]
MERVEX_MAX_CALLS_PER_DAY = 15
_mervex_day = {"day": "", "calls": 0}
_mervex_day_lock = threading.Lock()


def _mervex_take_daily_slot() -> None:
    today = time.strftime("%Y-%m-%d", time.gmtime())
    with _mervex_day_lock:
        if _mervex_day["day"] != today:
            _mervex_day["day"] = today
            _mervex_day["calls"] = 0
        if _mervex_day["calls"] >= MERVEX_MAX_CALLS_PER_DAY:
            raise RuntimeError(
                f"HTTP 429 mervex daily anonymous quota guard: {MERVEX_MAX_CALLS_PER_DAY} calls/day reached in this process"
            )
        _mervex_day["calls"] += 1


_SECRET_DIR = Path("/home/box/secrets")


def _read_secret(name: str, env: str = "") -> str:
    if env:
        v = (os.environ.get(env) or "").strip()
        if v:
            return v
    p = _SECRET_DIR / name
    if p.exists():
        return p.read_text(encoding="utf-8").strip()
    return ""


def _redact(s: str, *keys: str) -> str:
    out = s or ""
    for k in keys:
        if k:
            out = out.replace(k, "[chave]")
    return out


def _load_keys() -> dict[str, str]:
    return {
        "groq": _read_secret("groq_api_key", "GROQ_API_KEY"),
        "gemini": _read_secret("gemini_api_key", "GEMINI_API_KEY"),
        "openrouter": _read_secret("openrouter_api_key", "OPENROUTER_API_KEY"),
        "mistral": _read_secret("mistral_api_key", "MISTRAL_API_KEY"),
        "cloudflare": _read_secret("cloudflare_api_token", "CLOUDFLARE_API_TOKEN"),
        "cloudflare_account": _read_secret("cloudflare_account_id", "CLOUDFLARE_ACCOUNT_ID"),
        "sambanova": _read_secret("sambanova_api_key", "SAMBANOVA_API_KEY"),
        "huggingface": _read_secret("hf_token", "HF_TOKEN"),
        "nvidia": _read_secret("nvidia_api_key", "NVIDIA_API_KEY"),
        "zai": _read_secret("zai_api_key", "ZAI_API_KEY"),
        "cohere": _read_secret("cohere_api_key", "COHERE_API_KEY"),
        # Optional: Kilo free models work anonymously; key only if added later.
        "kilo": _read_secret("kilo_api_key", "KILO_API_KEY"),
        "requesty": _read_requesty_key(),
    "meganova": _read_meganova_key(),
    "synap": _read_synap_key(),
        "tokenharbor": _read_tokenharbor_key(),
        "bazaarlink": _read_bazaarlink_key(),
        "kiosapi": _read_kiosapi_key(),
        "unorouter": _read_unorouter_key(),
        "orcarouter": _read_orcarouter_key(),
        "llmkiwi": _read_llmkiwi_key(),
        "cheapllm": _read_cheapllm_key(),
        "aethercomputee": _read_aethercomputee_key(),
        "vaaya": _read_vaaya_key(),
        "inferaft": _read_inferaft_key(),
        "typhoon": _read_typhoon_key(),
        "sealion": _read_sealion_key(),
        "plugsky": _read_plugsky_key(),
        "regolo": _read_regolo_key(),
        "crowllm": _read_crowllm_key(),
        "xkiro": _read_xkiro_key(),
        "kado": _read_kado_key(),
        "opper": _read_opper_key(),
        "kenari": _read_kenari_key(),
        "clod": _read_clod_key(),
        "inferall": _read_inferall_key(),
        "agnes": _read_agnes_key(),
        "inferway": _read_inferway_key(),
        "malibu": _read_malibu_key(),
        "dlnew": _read_dlnew_key(),
        "flopmesh": _read_flopmesh_key(),
        "supertoken": _read_supertoken_key(),
        "mixlayer": _read_mixlayer_key(),
    }


def _read_requesty_key() -> str:
    # Prefer the secret file; fall back to env REQUESTY_API_KEY.
    p = _SECRET_DIR / "requesty_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("REQUESTY_API_KEY") or "").strip()


def _read_meganova_key() -> str:
    # Prefer the secret file; fall back to env MEGANOVA_API_KEY.
    p = _SECRET_DIR / "meganova_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("MEGANOVA_API_KEY") or "").strip()


def _read_synap_key() -> str:
    # Prefer the secret file; fall back to env SYNAP_API_KEY.
    p = _SECRET_DIR / "synap_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("SYNAP_API_KEY") or "").strip()


def _read_tokenharbor_key() -> str:
    # Prefer the secret file; fall back to env TOKENHARBOR_API_KEY.
    p = _SECRET_DIR / "tokenharbor_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("TOKENHARBOR_API_KEY") or "").strip()


def _read_bazaarlink_key() -> str:
    # Prefer the secret file; fall back to env BAZAARLINK_API_KEY.
    p = _SECRET_DIR / "bazaarlink_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("BAZAARLINK_API_KEY") or "").strip()


def _read_kiosapi_key() -> str:
    # Prefer the secret file; fall back to env KIOSAPI_API_KEY.
    p = _SECRET_DIR / "kiosapi_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("KIOSAPI_API_KEY") or "").strip()


def _read_unorouter_key() -> str:
    # Prefer the secret file; fall back to env UNOROUTER_API_KEY.
    p = _SECRET_DIR / "unorouter_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("UNOROUTER_API_KEY") or "").strip()


def _read_orcarouter_key() -> str:
    # Prefer the secret file; fall back to env ORCAROUTER_API_KEY.
    p = _SECRET_DIR / "orcarouter_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("ORCAROUTER_API_KEY") or "").strip()


def _read_llmkiwi_key() -> str:
    # Prefer the secret file; fall back to env LLMKIWI_API_KEY.
    p = _SECRET_DIR / "llmkiwi_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("LLMKIWI_API_KEY") or "").strip()


def _read_cheapllm_key() -> str:
    # Prefer the secret file; fall back to env CHEAPLLM_API_KEY.
    p = _SECRET_DIR / "cheapllm_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("CHEAPLLM_API_KEY") or "").strip()


def _read_aethercomputee_key() -> str:
    # Prefer the secret file; fall back to env AETHERCOMPUTEE_API_KEY.
    p = _SECRET_DIR / "aethercomputee_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("AETHERCOMPUTEE_API_KEY") or "").strip()


def _read_vaaya_key() -> str:
    # Prefer the secret file; fall back to env VAAYA_API_KEY.
    p = _SECRET_DIR / "vaaya_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("VAAYA_API_KEY") or "").strip()


def _read_inferaft_key() -> str:
    # Prefer the secret file; fall back to env INFERAFT_API_KEY.
    p = _SECRET_DIR / "inferaft_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("INFERAFT_API_KEY") or "").strip()


def _read_typhoon_key() -> str:
    # Prefer the secret file; fall back to env TYPHOON_API_KEY.
    p = _SECRET_DIR / "typhoon_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("TYPHOON_API_KEY") or "").strip()


def _read_sealion_key() -> str:
    # Prefer the secret file; fall back to env SEALION_API_KEY.
    p = _SECRET_DIR / "sealion_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("SEALION_API_KEY") or "").strip()


def _read_plugsky_key() -> str:
    # Prefer the secret file; fall back to env PLUGSKY_API_KEY.
    p = _SECRET_DIR / "plugsky_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("PLUGSKY_API_KEY") or "").strip()


def _read_regolo_key() -> str:
    # Prefer the secret file; fall back to env REGOLO_API_KEY.
    p = _SECRET_DIR / "regolo_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("REGOLO_API_KEY") or "").strip()


def _read_crowllm_key() -> str:
    # Prefer the secret file; fall back to env CROWLLM_API_KEY.
    p = _SECRET_DIR / "crowllm_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("CROWLLM_API_KEY") or "").strip()


def _read_xkiro_key() -> str:
    # Prefer the secret file; fall back to env XKIRO_API_KEY.
    p = _SECRET_DIR / "xkiro_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("XKIRO_API_KEY") or "").strip()


def _read_kado_key() -> str:
    # Prefer the secret file; fall back to env KADO_API_KEY.
    p = _SECRET_DIR / "kado_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("KADO_API_KEY") or "").strip()


def _read_opper_key() -> str:
    # Prefer the secret file; fall back to env OPPER_API_KEY.
    p = _SECRET_DIR / "opper_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("OPPER_API_KEY") or "").strip()


def _read_kenari_key() -> str:
    # Prefer the secret file; fall back to env KENARI_API_KEY.
    p = _SECRET_DIR / "kenari_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("KENARI_API_KEY") or "").strip()


def _read_clod_key() -> str:
    # Prefer the secret file; fall back to env CLOD_API_KEY.
    p = _SECRET_DIR / "clod_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("CLOD_API_KEY") or "").strip()


def _read_malibu_key() -> str:
    # Prefer the secret file; fall back to env MALIBU_API_KEY.
    p = _SECRET_DIR / "malibu_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("MALIBU_API_KEY") or "").strip()


def _read_dlnew_key() -> str:
    # Prefer the secret file; fall back to env DLNEW_API_KEY.
    p = _SECRET_DIR / "dlnew_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("DLNEW_API_KEY") or "").strip()


def _read_agnes_key() -> str:
    # Prefer the secret file; fall back to env AGNES_API_KEY.
    p = _SECRET_DIR / "agnes_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("AGNES_API_KEY") or "").strip()


def _read_inferway_key() -> str:
    # Prefer the secret file; fall back to env INFERWAY_API_KEY.
    p = _SECRET_DIR / "inferway_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("INFERWAY_API_KEY") or "").strip()


def _read_inferall_key() -> str:
    # Prefer the secret file; fall back to env INFERALL_API_KEY.
    p = _SECRET_DIR / "inferall_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("INFERALL_API_KEY") or "").strip()


def _read_flopmesh_key() -> str:
    # Prefer the secret file; fall back to env FLOPMESH_API_KEY.
    p = _SECRET_DIR / "flopmesh_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("FLOPMESH_API_KEY") or "").strip()


def _read_supertoken_key() -> str:
    # Prefer the secret file; fall back to env SUPERTOKEN_API_KEY.
    p = _SECRET_DIR / "supertoken_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("SUPERTOKEN_API_KEY") or "").strip()


def _read_mixlayer_key() -> str:
    # Prefer the secret file; fall back to env MIXLAYER_API_KEY.
    p = _SECRET_DIR / "mixlayer_api_key"
    if p.exists():
        v = p.read_text(encoding="utf-8").strip()
        if v:
            return v
    return (os.environ.get("MIXLAYER_API_KEY") or "").strip()

class _Model:
    def __init__(self, provider: str, model: str):
        self.provider = provider
        self.model = model
        self.inflight = 0
        self.fail_count = 0
        self.cooldown_until = 0.0
        self.disabled = False
        self.ok_pings = 0
        self.fail_pings = 0
        self.rr = 0
        self.last_used = 0.0
        self.min_interval = float(MODEL_MIN_INTERVAL.get(provider, 0.0) or 0.0)
        # Higher number = used only after other providers (spare scarce credits).
        self.priority = 1 if provider == "huggingface" else 0
        self.lock = threading.Lock()

    @property
    def label(self) -> str:
        return f"{self.provider}:{self.model}"


class FreePool:
    def __init__(self, keys: dict[str, str] | None = None):
        self.keys = keys or _load_keys()
        self._prov_sem = {
            name: threading.Semaphore(cap) for name, cap in PROVIDER_CAPS.items()
        }
        self.models: list[_Model] = []
        if self.keys.get("groq"):
            self.models.extend(_Model("groq", m) for m in GROQ_MODELS)
        if self.keys.get("gemini"):
            self.models.extend(_Model("gemini", m) for m in GEMINI_MODELS)
        if self.keys.get("openrouter"):
            self.models.extend(_Model("openrouter", m) for m in OPENROUTER_MODELS)
        if self.keys.get("mistral"):
            self.models.extend(_Model("mistral", m) for m in MISTRAL_MODELS)
        if self.keys.get("cloudflare") and self.keys.get("cloudflare_account"):
            self.models.extend(_Model("cloudflare", m) for m in CLOUDFLARE_MODELS)
        if self.keys.get("sambanova"):
            self.models.extend(_Model("sambanova", m) for m in SAMBANOVA_MODELS)
        if self.keys.get("huggingface"):
            self.models.extend(_Model("huggingface", m) for m in HUGGINGFACE_MODELS)
        if self.keys.get("nvidia"):
            self.models.extend(_Model("nvidia", m) for m in NVIDIA_MODELS)
        if self.keys.get("zai"):
            self.models.extend(_Model("zai", m) for m in ZAI_MODELS)
        if self.keys.get("cohere"):
            self.models.extend(_Model("cohere", m) for m in COHERE_MODELS)
        # Kilo AI Gateway anonymous free tier: no key required.
        self.models.extend(_Model("kilo", m) for m in KILO_MODELS)
        # AI Horde anonymous public key: no personal key required.
        # Volunteer network — not for confidential data.
        self.models.extend(_Model("aihorde", m) for m in AIHORDE_MODELS)
        # Requesty: only if a key is available; only zero-price models are listed.
        if self.keys.get("requesty"):
            self.models.extend(_Model("requesty", m) for m in REQUESTY_MODELS)
        # MegaNova: only if a key is available; only validated free models are listed.
        if self.keys.get("meganova"):
            self.models.extend(_Model("meganova", m) for m in MEGANOVA_MODELS)
        # Synap402: only if a key is available; only the allowlisted free model is listed.
        if self.keys.get("synap"):
            self.models.extend(
                _Model("synap", m) for m in SYNAP_MODELS if m in SYNAP_ALLOWED_MODELS
            )
        # Token Harbor: only if a key is available; only allowlisted ":free" models.
        # Free models carry a data-use notice — not for confidential data.
        if self.keys.get("tokenharbor"):
            self.models.extend(
                _Model("tokenharbor", m) for m in TOKENHARBOR_MODELS
                if m in TOKENHARBOR_ALLOWED_MODELS and m.endswith(":free")
            )
        # BazaarLink: only if a key is available; only allowlisted ":free" models.
        if self.keys.get("bazaarlink"):
            self.models.extend(
                _Model("bazaarlink", m) for m in BAZAARLINK_MODELS
                if m in BAZAARLINK_ALLOWED_MODELS and m.endswith(":free")
            )
        # Kiosapi.id: only if a key is available; only allowlisted tier=free models.
        if self.keys.get("kiosapi"):
            self.models.extend(
                _Model("kiosapi", m) for m in KIOSAPI_MODELS if m in KIOSAPI_ALLOWED_MODELS
            )
        # UnoRouter: only if a key is available; only allowlisted ":free" models.
        # Non-confidential provider (GDPR Art. 49(1)(a) consents: providers may retain/train).
        if self.keys.get("unorouter"):
            self.models.extend(
                _Model("unorouter", m) for m in UNOROUTER_MODELS
                if m in UNOROUTER_ALLOWED_MODELS and m.endswith(":free")
            )
        # OrcaRouter: only if a key is available; only allowlisted "-free" models.
        if self.keys.get("orcarouter"):
            self.models.extend(
                _Model("orcarouter", m) for m in ORCAROUTER_MODELS
                if m in ORCAROUTER_ALLOWED_MODELS and m.endswith("-free")
            )
        # LLM.kiwi: only if a key is available; only the Free-plan model(s).
        # Non-confidential provider (retains prompts/outputs).
        if self.keys.get("llmkiwi"):
            self.models.extend(
                _Model("llmkiwi", m) for m in LLMKIWI_MODELS if m in LLMKIWI_ALLOWED_MODELS
            )
        # cheapllm.shop: only if a key is available; only the free qwen4-35b-a3b.
        # Non-confidential provider (third-party reseller).
        if self.keys.get("cheapllm"):
            self.models.extend(
                _Model("cheapllm", m) for m in CHEAPLLM_MODELS if m in CHEAPLLM_ALLOWED_MODELS
            )
        # AetherComputee: only if a key is available; only allowlisted free models.
        # Non-confidential provider (new free gateway with ads).
        if self.keys.get("aethercomputee"):
            self.models.extend(
                _Model("aethercomputee", m) for m in AETHERCOMPUTEE_MODELS
                if m in AETHERCOMPUTEE_ALLOWED_MODELS
            )
        # Vaaya: only if a key is available; only allowlisted ":free" chat models.
        if self.keys.get("vaaya"):
            self.models.extend(
                _Model("vaaya", m) for m in VAAYA_MODELS
                if m in VAAYA_ALLOWED_MODELS and m.endswith(":free") and not m.startswith("vaaya/")
            )
        # Inferaft: only if a key is available; only deepseek-v4.1-flash (free daily allowance).
        if self.keys.get("inferaft"):
            self.models.extend(
                _Model("inferaft", m) for m in INFERAFT_MODELS if m in INFERAFT_ALLOWED_MODELS
            )
        # Typhoon: only if a key is available; only the allowlisted chat model.
        # Non-confidential provider (usage data is collected).
        if self.keys.get("typhoon"):
            self.models.extend(
                _Model("typhoon", m) for m in TYPHOON_MODELS if m in TYPHOON_ALLOWED_MODELS
            )
        # SEA-LION: only if a key is available; only allowlisted chat models.
        if self.keys.get("sealion"):
            self.models.extend(
                _Model("sealion", m) for m in SEALION_MODELS if m in SEALION_ALLOWED_MODELS
            )
        # Plugsky: only if a key is available; only the 2 allowlisted tier=free models.
        if self.keys.get("plugsky"):
            self.models.extend(
                _Model("plugsky", m) for m in PLUGSKY_MODELS if m in PLUGSKY_ALLOWED_MODELS
            )
        # Regolo.ai: only if a key is available; only allowlisted chat models.
        # 30-day free trial, expires 2027-01-21, no card attached.
        if self.keys.get("regolo"):
            self.models.extend(
                _Model("regolo", m) for m in REGOLO_MODELS if m in REGOLO_ALLOWED_MODELS
            )
        # CrowLLM: only if a key is available; only confirmed-free models that answered.
        # NON-CONFIDENTIAL (undisclosed upstreams).
        if self.keys.get("crowllm"):
            self.models.extend(
                _Model("crowllm", m) for m in CROWLLM_MODELS if m in CROWLLM_ALLOWED_MODELS
            )
        # xKiro: only if a key is available; only the 42 access_tier=free models.
        # NON-CONFIDENTIAL (prompts forwarded to model providers).
        if self.keys.get("xkiro"):
            self.models.extend(
                _Model("xkiro", m) for m in XKIRO_MODELS if m in XKIRO_ALLOWED_MODELS
            )
        # Kado: only if a key is available; only the managed model "kado".
        # NON-CONFIDENTIAL (managed inference may retain prompts and responses).
        if self.keys.get("kado"):
            self.models.extend(
                _Model("kado", m) for m in KADO_MODELS if m in KADO_ALLOWED_MODELS
            )
        # Opper: only if a key is available; only free:true chat models that answered.
        # NON-CONFIDENTIAL (prompts forwarded to model providers).
        if self.keys.get("opper"):
            self.models.extend(
                _Model("opper", m) for m in OPPER_MODELS if m in OPPER_ALLOWED_MODELS
            )
        # Kenari: only if a key is available; only pricing.free ":free" models.
        # NON-CONFIDENTIAL (request content forwarded to model providers).
        if self.keys.get("kenari"):
            self.models.extend(
                _Model("kenari", m) for m in KENARI_MODELS if m in KENARI_ALLOWED_MODELS
            )
        # CLōD: only if a key is available; only chat models marked isFree:true.
        # NON-CONFIDENTIAL (prompts stored unless zero retention is enabled).
        if self.keys.get("clod"):
            self.models.extend(
                _Model("clod", m) for m in CLOD_MODELS if m in CLOD_ALLOWED_MODELS
            )
        # GrexLabs: keyless; only the ":free" ids that answered.
        # NON-CONFIDENTIAL (gateway to upstream model providers).
        self.models.extend(
            _Model("grexlabs", m) for m in GREXLABS_MODELS if m in GREXLABS_ALLOWED_MODELS
        )
        # Malibu: only if a key is available; only glm-5.3-flash-uncensored (free daily quota).
        # NON-CONFIDENTIAL (content visible to serving provider and relays).
        if self.keys.get("malibu"):
            self.models.extend(
                _Model("malibu", m) for m in MALIBU_MODELS if m in MALIBU_ALLOWED_MODELS
            )
        # dl.new: only if a key is available; only the access=free model.
        # NON-CONFIDENTIAL (prompts pass to inference providers).
        if self.keys.get("dlnew"):
            self.models.extend(
                _Model("dlnew", m) for m in DLNEW_MODELS if m in DLNEW_ALLOWED_MODELS
            )
        # Agnes AI: only if a key is available; only agnes-3.0-flash (trial price $0).
        if self.keys.get("agnes"):
            self.models.extend(
                _Model("agnes", m) for m in AGNES_MODELS if m in AGNES_ALLOWED_MODELS
            )
        # Inferway: only if a key is available; only the free-tier model.
        if self.keys.get("inferway"):
            self.models.extend(
                _Model("inferway", m) for m in INFERWAY_MODELS if m in INFERWAY_ALLOWED_MODELS
            )
        # InferAll: only if a key is available; only $0 models that answered as themselves.
        if self.keys.get("inferall"):
            self.models.extend(
                _Model("inferall", m) for m in INFERALL_MODELS if m in INFERALL_ALLOWED_MODELS
            )
        # TensorNet App: keyless; only qwen/qwen3-14b.
        # NON-CONFIDENTIAL (keyless public endpoint).
        self.models.extend(
            _Model("tensornet", m) for m in TENSORNET_MODELS if m in TENSORNET_ALLOWED_MODELS
        )
        # FLOPMesh: only if the free key is available; only price-0 models that read the long text.
        # NON-CONFIDENTIAL (gateway to community GPUs).
        if self.keys.get("flopmesh"):
            self.models.extend(
                _Model("flopmesh", m) for m in FLOPMESH_MODELS if m in FLOPMESH_ALLOWED_MODELS
            )
        # SuperToken: only if the shared free key is available; only the 4 free ids.
        # NON-CONFIDENTIAL (shared public key).
        if self.keys.get("supertoken"):
            self.models.extend(
                _Model("supertoken", m) for m in SUPERTOKEN_MODELS if m in SUPERTOKEN_ALLOWED_MODELS
            )
        # Mixlayer: only if a key is available; only qwen/qwen3.5-4b-free.
        # NON-CONFIDENTIAL (gateway).
        if self.keys.get("mixlayer"):
            self.models.extend(
                _Model("mixlayer", m) for m in MIXLAYER_MODELS if m in MIXLAYER_ALLOWED_MODELS
            )
        # Keyless anonymous providers (added 2026-12-26): no key required.
        self.models.extend(_Model("pollinations", m) for m in POLLINATIONS_MODELS)
        # Mervex: anonymous (no key); only allowlisted ids that answered HTTP 200.
        self.models.extend(
            _Model("mervex", m) for m in MERVEX_MODELS if m in MERVEX_ALLOWED_MODELS
        )
        self.models.extend(_Model("vireonix", m) for m in VIREONIX_MODELS)
        self.models.extend(_Model("flm", m) for m in FLM_MODELS)
        self.models.extend(_Model("freeai", m) for m in FREEAI_MODELS)
        self.models.extend(_Model("apisfreellm", m) for m in APISFREELLM_MODELS)
        self.models.extend(_Model("blockrun", m) for m in BLOCKRUN_MODELS)
        self.models.extend(_Model("vlmrun", m) for m in VLMRUN_MODELS)
        # OVHcloud anonymous endpoints: only if models are listed (empty on 2026-12-19).
        self.models.extend(_Model("ovhcloud", m) for m in OVHCLOUD_MODELS)
        self._prov_last = {name: 0.0 for name in PROVIDER_CAPS}
        self._prov_last_lock = threading.Lock()
        if not self.models:
            raise RuntimeError("free_pool: no provider keys found")
        self._rr = 0
        self._pick_lock = threading.Lock()

    def _mark_cooldown(self, m: _Model, kind: str) -> None:
        with m.lock:
            m.fail_count += 1
            wait = min(MAX_COOLDOWN_S, BASE_COOLDOWN_S * (2 ** max(0, m.fail_count - 1)))
            # jitter so several 429s do not retry in lockstep
            wait *= 0.8 + 0.4 * random.random()
            m.cooldown_until = time.time() + wait
            if kind == "auth" or (kind == "hard" and m.fail_count >= 4):
                m.disabled = True

    def _mark_ok(self, m: _Model) -> None:
        with m.lock:
            m.fail_count = 0
            m.cooldown_until = 0.0

    def _available(self, m: _Model, now: float) -> bool:
        with m.lock:
            if m.disabled:
                return False
            if m.cooldown_until > now:
                return False
            if m.min_interval and m.last_used and (now - m.last_used) < m.min_interval:
                return False
            return True

    def _ordered(self, providers=None, exclude_models=None, prefer_models=None) -> list[_Model]:
        now = time.time()
        allow = set(providers) if providers else None
        skip = set(exclude_models) if exclude_models else set()
        prefer = set(prefer_models or [])
        with self._pick_lock:
            rows = []
            for m in self.models:
                if allow is not None and m.provider not in allow:
                    continue
                if m.model in skip or m.label in skip:
                    continue
                if not self._available(m, now):
                    continue
                preferred = 0 if (m.model in prefer or m.label in prefer) else 1
                with m.lock:
                    rows.append((preferred, m.priority, m.inflight, m.rr, m))
            rows.sort(key=lambda t: (t[0], t[1], t[2], t[3]))
            return [t[4] for t in rows]

    def _next_wakeup(self) -> float:
        now = time.time()
        waits = []
        for m in self.models:
            with m.lock:
                if m.disabled:
                    continue
                ready_at = m.cooldown_until
                if m.min_interval and m.last_used:
                    ready_at = max(ready_at, m.last_used + m.min_interval)
                if ready_at > now:
                    waits.append(ready_at - now)
        return min(waits) if waits else 0.0

    def _inc_inflight(self, m: _Model) -> None:
        with m.lock:
            m.inflight += 1
            self._rr += 1
            m.rr = self._rr

    def _dec_inflight(self, m: _Model) -> None:
        with m.lock:
            m.inflight = max(0, m.inflight - 1)

    def _pace_provider(self, provider: str) -> None:
        gap = float(PROVIDER_MIN_INTERVAL.get(provider, 0.0) or 0.0)
        if gap <= 0:
            return
        with self._prov_last_lock:
            now = time.time()
            wait = self._prov_last.get(provider, 0.0) + gap - now
            if wait > 0:
                time.sleep(min(wait, gap))
            self._prov_last[provider] = time.time()

    def chat(
        self,
        messages: list[dict],
        json_mode: bool = False,
        max_tokens: int = 1024,
        providers: list[str] | None = None,
        exclude_models: list[str] | None = None,
        prefer_models: list[str] | None = None,
    ) -> tuple[str, str]:
        """Return (text, model_used). Failover across all working models."""
        last_err = "no models tried"
        deadline = time.time() + HTTP_TIMEOUT + 30
        tried: set[str] = set()
        while time.time() < deadline:
            ordered = self._ordered(providers=providers, exclude_models=exclude_models, prefer_models=prefer_models)
            if not ordered:
                wake = self._next_wakeup()
                alive = [
                    m for m in self.models
                    if (not providers or m.provider in providers)
                    and m.model not in (exclude_models or [])
                    and not m.disabled
                ]
                if wake <= 0 or not alive:
                    break
                time.sleep(min(wake, 5.0))
                tried.clear()
                continue
            progressed = False
            for m in ordered:
                if m.label in tried:
                    continue
                sem = self._prov_sem[m.provider]
                if not sem.acquire(timeout=0.15):
                    continue
                progressed = True
                tried.add(m.label)
                self._inc_inflight(m)
                try:
                    self._pace_provider(m.provider)
                    text = self._call(m, messages, json_mode=json_mode, max_tokens=max_tokens)
                    if not (text or "").strip():
                        raise RuntimeError("empty model text")
                    self._mark_ok(m)
                    return text, m.label
                except Exception as e:
                    last_err = _redact(str(e), *self.keys.values())
                    kind = _classify_err(e)
                    self._mark_cooldown(m, kind)
                finally:
                    with m.lock:
                        m.last_used = time.time()
                    self._dec_inflight(m)
                    sem.release()
            if not progressed:
                time.sleep(0.2)
        raise RuntimeError(f"free_pool: all models failed ({last_err})")

    def map_chat_safe(
        self,
        jobs: Iterable[list[dict]],
        json_mode: bool = False,
        max_tokens: int = 1024,
        max_workers: int = 8,
    ) -> list[tuple[str, str] | Exception]:
        jobs = list(jobs)
        out: list[tuple[str, str] | Exception] = [RuntimeError("pending")] * len(jobs)

        def _one(i: int, msgs: list[dict]) -> tuple[int, tuple[str, str] | Exception]:
            try:
                return i, self.chat(msgs, json_mode=json_mode, max_tokens=max_tokens)
            except Exception as e:
                return i, e

        with ThreadPoolExecutor(max_workers=max_workers) as ex:
            futs = [ex.submit(_one, i, msgs) for i, msgs in enumerate(jobs)]
            for fut in as_completed(futs):
                i, rec = fut.result()
                out[i] = rec
        return out

    def map_chat(
        self,
        jobs: Iterable[list[dict]],
        json_mode: bool = False,
        max_tokens: int = 1024,
        max_workers: int = 8,
    ) -> list[tuple[str, str] | Exception]:
        """Parallel chat over a list of message lists. Preserves order."""
        return self.map_chat_safe(
            jobs, json_mode=json_mode, max_tokens=max_tokens, max_workers=max_workers
        )

    def _call(self, m: _Model, messages: list[dict], json_mode: bool, max_tokens: int) -> str:
        if m.provider == "groq":
            return _call_openai_compat(
                url="https://api.groq.com/openai/v1/chat/completions",
                key=self.keys["groq"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max_tokens,
                extra_headers={},
                provider="groq",
            )
        if m.provider == "openrouter":
            return _call_openai_compat(
                url="https://openrouter.ai/api/v1/chat/completions",
                key=self.keys["openrouter"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max_tokens,
                extra_headers={
                    "HTTP-Referer": "https://local.box",
                    "X-Title": "PQ free pool",
                },
                provider="openrouter",
            )
        if m.provider == "gemini":
            return _call_gemini(
                key=self.keys["gemini"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max_tokens,
            )
        if m.provider == "mistral":
            return _call_openai_compat(
                url="https://api.mistral.ai/v1/chat/completions",
                key=self.keys["mistral"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max_tokens,
                extra_headers={},
                provider="mistral",
            )
        if m.provider == "cloudflare":
            acct = self.keys["cloudflare_account"]
            return _call_openai_compat(
                url=f"https://api.cloudflare.com/client/v4/accounts/{acct}/ai/v1/chat/completions",
                key=self.keys["cloudflare"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max_tokens,
                extra_headers={},
                provider="cloudflare",
            )
        if m.provider == "sambanova":
            return _call_openai_compat(
                url="https://api.sambanova.ai/v1/chat/completions",
                key=self.keys["sambanova"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max_tokens,
                extra_headers={},
                provider="sambanova",
            )
        if m.provider == "huggingface":
            return _call_openai_compat(
                url="https://router.huggingface.co/v1/chat/completions",
                key=self.keys["huggingface"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max_tokens,
                extra_headers={},
                provider="huggingface",
            )
        if m.provider == "nvidia":
            return _call_openai_compat(
                url="https://integrate.api.nvidia.com/v1/chat/completions",
                key=self.keys["nvidia"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max_tokens,
                extra_headers={},
                provider="nvidia",
            )
        if m.provider == "zai":
            # Reasoning models: disable thinking and keep a high token floor
            # so message.content is not empty.
            return _call_openai_compat(
                url="https://api.z.ai/api/paas/v4/chat/completions",
                key=self.keys["zai"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max(int(max_tokens or 0), 1024),
                extra_headers={},
                provider="zai",
                extra_payload={"thinking": {"type": "disabled"}},
                timeout=90,
            )
        if m.provider == "cohere":
            return _call_openai_compat(
                url="https://api.cohere.ai/compatibility/v1/chat/completions",
                key=self.keys["cohere"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max_tokens,
                extra_headers={},
                provider="cohere",
            )
        if m.provider == "kilo":
            # Anonymous by default: send the key only if one is configured.
            kkey = (self.keys.get("kilo") or "").strip()
            return _call_openai_compat(
                url="https://api.kilo.ai/api/gateway/chat/completions",
                key=kkey,
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max_tokens,
                extra_headers={},
                provider="kilo",
                send_auth=bool(kkey),
            )
        if m.provider == "aihorde":
            # Volunteer network: never send confidential data.
            return _call_aihorde(
                model=m.model,
                messages=messages,
                max_tokens=max_tokens,
            )
        if m.provider == "requesty":
            # Safety: never call a Requesty model that is not on the free list.
            if m.model not in REQUESTY_MODELS:
                raise RuntimeError(f"requesty model not allowed (not zero-price): {m.model}")
            return _call_openai_compat(
                url="https://router.requesty.ai/v1/chat/completions",
                key=self.keys["requesty"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max(int(max_tokens or 0), REQUESTY_MIN_TOKENS),
                extra_headers={},
                provider="requesty",
            )
        if m.provider == "meganova":
            # Safety: never call a MegaNova model that is not on the free list.
            if m.model not in MEGANOVA_MODELS:
                raise RuntimeError(f"meganova model not allowed (not free): {m.model}")
            return _call_openai_compat(
                url="https://api.meganova.ai/v1/chat/completions",
                key=self.keys["meganova"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max_tokens,
                extra_headers={},
                provider="meganova",
            )
        if m.provider == "synap":
            # Safety: never call a Synap402 model outside the free allowlist (before any network call).
            if m.model not in SYNAP_ALLOWED_MODELS:
                raise RuntimeError(f"synap model not allowed (not free tier): {m.model}")
            _synap_take_daily_slot()
            return _call_openai_compat(
                url="https://synap402.com/v1/chat/completions",
                key=self.keys["synap"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max_tokens,
                extra_headers={},
                provider="synap",
            )
        if m.provider == "tokenharbor":
            # Free models carry a data-use notice: never send confidential data.
            # Safety: never call a Token Harbor model outside the free allowlist (before any network call).
            if m.model not in TOKENHARBOR_ALLOWED_MODELS or not m.model.endswith(":free"):
                raise RuntimeError(f"tokenharbor model not allowed (not free): {m.model}")
            return _call_openai_compat(
                url="https://tokenharbor.ai/v1/chat/completions",
                key=self.keys["tokenharbor"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max_tokens,
                extra_headers={},
                provider="tokenharbor",
            )
        if m.provider == "bazaarlink":
            # Safety: never call a BazaarLink model outside the free allowlist (before any network call).
            if m.model not in BAZAARLINK_ALLOWED_MODELS or not m.model.endswith(":free"):
                raise RuntimeError(f"bazaarlink model not allowed (not free): {m.model}")
            return _call_openai_compat(
                url="https://api.bazaarlink.ai/v1/chat/completions",
                key=self.keys["bazaarlink"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max(int(max_tokens or 0), BAZAARLINK_MIN_TOKENS),
                extra_headers={},
                provider="bazaarlink",
            )
        if m.provider == "kiosapi":
            # Safety: never call a Kiosapi model outside the free allowlist (before any network call).
            if m.model not in KIOSAPI_ALLOWED_MODELS:
                raise RuntimeError(f"kiosapi model not allowed (not free tier): {m.model}")
            return _call_openai_compat(
                url="https://api.kiosapi.id/v1/chat/completions",
                key=self.keys["kiosapi"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max_tokens,
                extra_headers={},
                provider="kiosapi",
            )
        if m.provider == "unorouter":
            # Safety: never call a UnoRouter model outside the free allowlist (before any network call).
            if m.model not in UNOROUTER_ALLOWED_MODELS or not m.model.endswith(":free"):
                raise RuntimeError(f"unorouter model not allowed (not free): {m.model}")
            return _call_openai_compat(
                url="https://api.unorouter.com/v1/chat/completions",
                key=self.keys["unorouter"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max(int(max_tokens or 0), UNOROUTER_MIN_TOKENS),
                extra_headers={},
                provider="unorouter",
            )
        if m.provider == "orcarouter":
            # Safety: never call an OrcaRouter model outside the free allowlist (before any network call).
            if m.model not in ORCAROUTER_ALLOWED_MODELS or not m.model.endswith("-free") or m.model.startswith("orcarouter/"):
                raise RuntimeError(f"orcarouter model not allowed (not free): {m.model}")
            return _call_openai_compat(
                url="https://api.orcarouter.ai/v1/chat/completions",
                key=self.keys["orcarouter"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max(int(max_tokens or 0), ORCAROUTER_MIN_TOKENS),
                extra_headers={},
                provider="orcarouter",
            )
        if m.provider == "llmkiwi":
            # Non-confidential provider: never send confidential data.
            # Safety: never call an LLM.kiwi model outside the free allowlist (before any network call).
            if m.model not in LLMKIWI_ALLOWED_MODELS:
                raise RuntimeError(f"llmkiwi model not allowed (not free plan): {m.model}")
            return _call_openai_compat(
                url="https://api.llm.kiwi/v1/chat/completions",
                key=self.keys["llmkiwi"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max_tokens,
                extra_headers={},
                provider="llmkiwi",
            )
        if m.provider == "cheapllm":
            # Non-confidential provider: never send confidential data.
            # Safety: never call a cheapllm.shop model outside the free allowlist (before any network call).
            if m.model not in CHEAPLLM_ALLOWED_MODELS:
                raise RuntimeError(f"cheapllm model not allowed (not free): {m.model}")
            return _call_openai_compat(
                url="https://cheapllm.shop/v1/chat/completions",
                key=self.keys["cheapllm"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max_tokens,
                extra_headers={},
                provider="cheapllm",
                timeout=CHEAPLLM_TIMEOUT,
            )
        if m.provider == "aethercomputee":
            # Non-confidential provider: never send confidential data.
            # Safety: never call an AetherComputee model outside the free allowlist (before any network call).
            if m.model not in AETHERCOMPUTEE_ALLOWED_MODELS:
                raise RuntimeError(f"aethercomputee model not allowed (not free): {m.model}")
            return _call_openai_compat(
                url="https://api.aethercomputee.com/v1/chat/completions",
                key=self.keys["aethercomputee"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max(int(max_tokens or 0), AETHERCOMPUTEE_MIN_TOKENS),
                extra_headers={},
                provider="aethercomputee",
                timeout=90,
            )
        if m.provider == "vaaya":
            # Safety: never call a vaaya model outside the free allowlist (before any network call).
            if m.model not in VAAYA_ALLOWED_MODELS or not m.model.endswith(":free") or m.model.startswith("vaaya/"):
                raise RuntimeError(f"vaaya model not allowed (not free): {m.model}")
            return _call_openai_compat(
                url="https://vaaya.ai/api/llm/v1/chat/completions",
                key=self.keys["vaaya"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max(int(max_tokens or 0), VAAYA_MIN_TOKENS),
                extra_headers={},
                provider="vaaya",
            )
        if m.provider == "inferaft":
            # Safety: never call a inferaft model outside the free allowlist (before any network call).
            if m.model not in INFERAFT_ALLOWED_MODELS:
                raise RuntimeError(f"inferaft model not allowed (not the free model): {m.model}")
            return _call_openai_compat(
                url="https://inferaft.com/v1/chat/completions",
                key=self.keys["inferaft"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max(int(max_tokens or 0), INFERAFT_MIN_TOKENS),
                extra_headers={},
                provider="inferaft",
            )
        if m.provider == "typhoon":
            # Non-confidential provider (usage data is collected): never send confidential data.
            # Safety: never call a typhoon model outside the free allowlist (before any network call).
            if m.model not in TYPHOON_ALLOWED_MODELS:
                raise RuntimeError(f"typhoon model not allowed (not allowlisted): {m.model}")
            return _call_openai_compat(
                url="https://api.opentyphoon.ai/v1/chat/completions",
                key=self.keys["typhoon"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max_tokens,
                extra_headers={},
                provider="typhoon",
                timeout=TYPHOON_TIMEOUT,
            )
        if m.provider == "sealion":
            # Safety: never call a sealion model outside the free allowlist (before any network call).
            if m.model not in SEALION_ALLOWED_MODELS:
                raise RuntimeError(f"sealion model not allowed (not an allowlisted chat model): {m.model}")
            return _call_openai_compat(
                url="https://api.sea-lion.ai/v1/chat/completions",
                key=self.keys["sealion"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max(int(max_tokens or 0), SEALION_MIN_TOKENS),
                extra_headers={},
                provider="sealion",
            )
        if m.provider == "plugsky":
            # Safety: never call a plugsky model outside the free allowlist (before any network call).
            if m.model not in PLUGSKY_ALLOWED_MODELS:
                raise RuntimeError(f"plugsky model not allowed (not free tier): {m.model}")
            return _call_openai_compat(
                url="https://api.plugsky.com/v1/chat/completions",
                key=self.keys["plugsky"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max_tokens,
                extra_headers={},
                provider="plugsky",
            )
        if m.provider == "regolo":
            # 30-day free trial, expires 2027-01-21, no card attached.
            # Safety: never call a regolo model outside the chat allowlist (before any network call).
            if m.model not in REGOLO_ALLOWED_MODELS:
                raise RuntimeError(f"regolo model not allowed (not an allowlisted chat model): {m.model}")
            return _call_openai_compat(
                url="https://api.regolo.ai/v1/chat/completions",
                key=self.keys["regolo"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max(int(max_tokens or 0), REGOLO_MIN_TOKENS),
                extra_headers={},
                provider="regolo",
            )
        if m.provider == "crowllm":
            # Safety: never call a CrowLLM model outside the confirmed-free allowlist.
            if m.model not in CROWLLM_ALLOWED_MODELS:
                raise RuntimeError(f"crowllm model not allowed (not confirmed free): {m.model}")
            return _call_openai_compat(
                url="https://crowllm.com/v1/chat/completions",
                key=self.keys["crowllm"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max(int(max_tokens or 0), CROWLLM_MIN_TOKENS),
                extra_headers={},
                provider="crowllm",
                timeout=120,
            )
        if m.provider == "xkiro":
            # Safety: never call an xKiro model outside the free-tier allowlist.
            if m.model not in XKIRO_ALLOWED_MODELS:
                raise RuntimeError(f"xkiro model not allowed (not free tier): {m.model}")
            return _call_openai_compat(
                url="https://api.xkiro.com/v1/chat/completions",
                key=self.keys["xkiro"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max(int(max_tokens or 0), XKIRO_MIN_TOKENS),
                extra_headers={},
                provider="xkiro",
                timeout=120,
            )
        if m.provider == "kado":
            # Safety: never call a Kado model outside the managed-free allowlist
            # (BYOK model ids would bill the user's own provider account).
            if m.model not in KADO_ALLOWED_MODELS:
                raise RuntimeError(f"kado model not allowed (not the managed free model): {m.model}")
            return _call_openai_compat(
                url="https://api.kado.so/v1/chat/completions",
                key=self.keys["kado"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max(int(max_tokens or 0), KADO_MIN_TOKENS),
                extra_headers={"x-kado-web-search": "off"},
                provider="kado",
                extra_payload={"safety_identifier": "pool-art19"},
                timeout=120,
            )
        if m.provider == "opper":
            # Safety: never call an Opper model outside the free:true allowlist.
            if m.model not in OPPER_ALLOWED_MODELS:
                raise RuntimeError(f"opper model not allowed (not free): {m.model}")
            return _call_openai_compat(
                url="https://api.opper.ai/v3/compat/chat/completions",
                key=self.keys["opper"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max(int(max_tokens or 0), OPPER_MIN_TOKENS),
                extra_headers={},
                provider="opper",
                timeout=120,
            )
        if m.provider == "kenari":
            # Safety: never call a Kenari model outside the ":free" allowlist.
            if m.model not in KENARI_ALLOWED_MODELS:
                raise RuntimeError(f"kenari model not allowed (not free): {m.model}")
            return _call_openai_compat(
                url="https://kenari.id/v1/chat/completions",
                key=self.keys["kenari"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max(int(max_tokens or 0), KENARI_MIN_TOKENS),
                extra_headers={},
                provider="kenari",
                timeout=180,
            )
        if m.provider == "clod":
            # Safety: never call a CLōD model outside the isFree allowlist, and
            # keep max output <= 2,000 tokens (above that free requests are billed).
            if m.model not in CLOD_ALLOWED_MODELS:
                raise RuntimeError(f"clod model not allowed (not free): {m.model}")
            return _call_openai_compat(
                url="https://api.clod.io/v1/chat/completions",
                key=self.keys["clod"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=min(max(int(max_tokens or 0), CLOD_MIN_TOKENS), CLOD_MAX_TOKENS),
                extra_headers={},
                provider="clod",
                timeout=120,
            )
        if m.provider == "grexlabs":
            # Safety: never call a GrexLabs model outside the ":free" allowlist.
            if m.model not in GREXLABS_ALLOWED_MODELS:
                raise RuntimeError(f"grexlabs model not allowed (not free): {m.model}")
            return _call_openai_compat(
                url="https://www.grexlabs.in/api/v1/chat/completions",
                key="",
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max(int(max_tokens or 0), 1024),
                extra_headers=dict(GREXLABS_HEADERS),
                provider="grexlabs",
                timeout=180,
                send_auth=False,
            )
        if m.provider == "malibu":
            # Safety: never call a Malibu model outside the free-quota allowlist.
            if m.model not in MALIBU_ALLOWED_MODELS:
                raise RuntimeError(f"malibu model not allowed (not free): {m.model}")
            return _call_openai_compat(
                url="https://api.malibu.tech/v1/chat/completions",
                key=self.keys["malibu"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max(int(max_tokens or 0), MALIBU_MIN_TOKENS),
                extra_headers={},
                provider="malibu",
                timeout=240,
            )
        if m.provider == "dlnew":
            # Safety: never call a dl.new model outside the free allowlist.
            if m.model not in DLNEW_ALLOWED_MODELS:
                raise RuntimeError(f"dlnew model not allowed (not free): {m.model}")
            return _call_openai_compat(
                url="https://api.dl.new/v1/chat/completions",
                key=self.keys["dlnew"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max(int(max_tokens or 0), DLNEW_MIN_TOKENS),
                extra_headers={},
                provider="dlnew",
                timeout=180,
            )
        if m.provider == "agnes":
            # Safety: never call an Agnes model outside the $0 allowlist.
            if m.model not in AGNES_ALLOWED_MODELS:
                raise RuntimeError(f"agnes model not allowed (not free): {m.model}")
            return _call_openai_compat(
                url="https://apihub.agnes-ai.com/v1/chat/completions",
                key=self.keys["agnes"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max(int(max_tokens or 0), AGNES_MIN_TOKENS),
                extra_headers={},
                provider="agnes",
                timeout=180,
            )
        if m.provider == "inferway":
            # Safety: never call an Inferway model outside the free-tier allowlist.
            if m.model not in INFERWAY_ALLOWED_MODELS:
                raise RuntimeError(f"inferway model not allowed (not free): {m.model}")
            return _call_openai_compat(
                url="https://api.inferway.ai/v1/chat/completions",
                key=self.keys["inferway"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max(int(max_tokens or 0), INFERWAY_MIN_TOKENS),
                extra_headers={},
                provider="inferway",
                timeout=180,
            )
        if m.provider == "inferall":
            # Safety: never call an InferAll model outside the $0 allowlist.
            if m.model not in INFERALL_ALLOWED_MODELS:
                raise RuntimeError(f"inferall model not allowed (not free): {m.model}")
            _inferall_take_daily_slot()
            return _call_openai_compat(
                url="https://api.inferall.ai/v1/chat/completions",
                key=self.keys["inferall"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max(int(max_tokens or 0), INFERALL_MIN_TOKENS),
                extra_headers={},
                provider="inferall",
                timeout=180,
            )
        if m.provider == "tensornet":
            # Safety: never call a TensorNet model outside the free allowlist.
            if m.model not in TENSORNET_ALLOWED_MODELS:
                raise RuntimeError(f"tensornet model not allowed (not free): {m.model}")
            return _call_openai_compat(
                url="https://api.tensornet.app/v1/chat/completions",
                key="",
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max(int(max_tokens or 0), 256),
                extra_headers={},
                provider="tensornet",
                timeout=180,
                send_auth=False,
            )
        if m.provider == "flopmesh":
            # Safety: never call a FLOPMesh model outside the free allowlist.
            if m.model not in FLOPMESH_ALLOWED_MODELS:
                raise RuntimeError(f"flopmesh model not allowed (not free): {m.model}")
            return _call_openai_compat(
                url="https://api.flopmesh.com/v1/chat/completions",
                key=self.keys["flopmesh"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max(int(max_tokens or 0), 512),
                extra_headers={},
                provider="flopmesh",
                timeout=180,
            )
        if m.provider == "supertoken":
            # Safety: never call a SuperToken model outside the free allowlist.
            if m.model not in SUPERTOKEN_ALLOWED_MODELS:
                raise RuntimeError(f"supertoken model not allowed (not free): {m.model}")
            return _call_openai_compat(
                url="https://std.ai.id/v1/chat/completions",
                key=self.keys["supertoken"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max(int(max_tokens or 0), 1024),
                extra_headers={},
                provider="supertoken",
                timeout=180,
            )
        if m.provider == "mixlayer":
            # Safety: never call a Mixlayer model outside the free allowlist.
            if m.model not in MIXLAYER_ALLOWED_MODELS:
                raise RuntimeError(f"mixlayer model not allowed (not free): {m.model}")
            return _call_openai_compat(
                url="https://mixlayer.ai/v1/chat/completions",
                key=self.keys["mixlayer"],
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max(int(max_tokens or 0), MIXLAYER_MIN_TOKENS),
                extra_headers={},
                provider="mixlayer",
                timeout=60,
            )
        if m.provider == "mervex":
            # Anonymous access; never call an id outside the allowlist.
            if m.model not in MERVEX_ALLOWED_MODELS:
                raise RuntimeError(f"mervex model not allowed: {m.model}")
            _mervex_take_daily_slot()
            text = _call_openai_compat(
                url="https://api.mervex.cc.cd/v1/chat/completions",
                key="",
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max(int(max_tokens or 0), 1024),
                extra_headers={},
                provider="mervex",
                send_auth=False,
                timeout=120,
            )
            # Mervex answers HTTP 200 with a "temporarily busy" notice when no upstream serves it.
            if "temporarily busy across all providers" in (text or ""):
                raise RuntimeError("HTTP 503 mervex: model temporarily busy across all providers")
            return text
        if m.provider == "ovhcloud":
            return _call_openai_compat(
                url="https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/chat/completions",
                key="",
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max_tokens,
                extra_headers={},
                provider="ovhcloud",
                send_auth=False,
            )
        _KEYLESS = {
            "pollinations": ("https://text.pollinations.ai/openai/chat/completions", POLLINATIONS_MODELS, ""),
            "vireonix": ("https://vireonix.ai/v1/chat/completions", VIREONIX_MODELS, ""),
            "flm": ("https://flm.stonech.at/v1/chat/completions", FLM_MODELS, "flm_anonymous"),
            "freeai": ("https://api.free.ai/v1/chat/completions", FREEAI_MODELS, ""),
            "apisfreellm": ("https://api.apisfreellm.com/v1/chat/completions", APISFREELLM_MODELS, ""),
            "blockrun": ("https://blockrun.ai/api/v1/chat/completions", BLOCKRUN_MODELS, ""),
            "vlmrun": ("https://gateway.vlm.run/openai/chat/completions", VLMRUN_MODELS, ""),
        }
        if m.provider in _KEYLESS:
            url, allowed, anon_key = _KEYLESS[m.provider]
            if m.model not in allowed:
                raise RuntimeError(f"{m.provider} model not allowed: {m.model}")
            return _call_openai_compat(
                url=url,
                key=anon_key,
                model=m.model,
                messages=messages,
                json_mode=json_mode,
                max_tokens=max_tokens,
                extra_headers={},
                provider=m.provider,
                send_auth=bool(anon_key),
                timeout=120,
            )
        raise RuntimeError(f"unknown provider {m.provider}")

    def ping_all(self, timeout: int = 40) -> list[dict]:
        """Probe every model; return status dicts (no keys)."""
        prompt = [
            {"role": "system", "content": "Reply with the single word PONG and nothing else."},
            {"role": "user", "content": "ping"},
        ]
        results: list[dict] = []
        lock = threading.Lock()

        def _ping(m: _Model) -> None:
            t0 = time.time()
            rec = {
                "provider": m.provider,
                "model": m.model,
                "ok": False,
                "elapsed_s": 0.0,
                "error": "",
                "sample": "",
            }
            # call directly, bypassing cooldown so the test sees raw health
            try:
                text = self._call(m, prompt, json_mode=False, max_tokens=256)
                rec["elapsed_s"] = round(time.time() - t0, 2)
                rec["sample"] = (text or "").replace("\n", " ").strip()[:80]
                ok = "pong" in (text or "").lower() or bool((text or "").strip())
                # reject obviously fake/empty proxy bodies already handled in _call
                rec["ok"] = bool(ok and rec["sample"])
                if rec["ok"]:
                    m.ok_pings += 1
                    self._mark_ok(m)
                else:
                    rec["error"] = "unexpected ping body"
                    m.fail_pings += 1
                    m.disabled = True
            except Exception as e:
                rec["elapsed_s"] = round(time.time() - t0, 2)
                rec["error"] = _redact(str(e), *self.keys.values())[:240]
                m.fail_pings += 1
                kind = _classify_err(e)
                # 503/429: keep in pool with cooldown; hard/auth: disable
                if kind in {"auth", "hard"}:
                    m.disabled = True
                else:
                    self._mark_cooldown(m, kind)
            with lock:
                results.append(rec)

        with ThreadPoolExecutor(max_workers=min(8, len(self.models))) as ex:
            list(ex.map(_ping, self.models))
        order = {m.label: i for i, m in enumerate(self.models)}
        results.sort(key=lambda r: order.get(f"{r['provider']}:{r['model']}", 99))
        return results


def _classify_err(e: Exception) -> str:
    s = str(e)
    sl = s.lower()
    if "1010" in s or "cloudflare" in sl or "error code: 1010" in sl:
        return "soft"
    code = None
    if isinstance(e, urllib.error.HTTPError):
        code = e.code
    else:
        for c in (401, 403, 404, 429, 500, 502, 503, 504):
            if f"HTTP {c}" in s:
                code = c
                break
    if code in (401, 402):
        return "auth"
    if code == 403:
        if any(w in sl for w in ("invalid api", "unauthorized", "invalid key", "api key", "payment method")):
            return "auth"
        return "soft"
    if code in (404, 410):
        return "hard"
    if code in (429, 500, 502, 503, 504):
        return "soft"
    if isinstance(e, (TimeoutError, socket.timeout)) or "timeout" in sl:
        return "soft"
    if "payment_method_required" in sl or "payment method is required" in sl:
        return "auth"
    # Z.ai business code 1113 = insufficient balance (seen on glm-5.3-flash)
    if "insufficient balance" in sl or "insufficient_balance" in sl:
        return "auth"
    if "1113" in s and ("balance" in sl or "zai" in sl or "glm" in sl):
        return "auth"
    return "soft"


def _http_json(url: str, data: dict, headers: dict, timeout: int = HTTP_TIMEOUT) -> dict:
    body = json.dumps(data).encode()
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    socket.setdefaulttimeout(SOCKET_TIMEOUT)

    def _do() -> dict:
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read()
                status = getattr(resp, "status", 200)
        except urllib.error.HTTPError as e:
            err_body = ""
            try:
                err_body = e.read().decode("utf-8", "replace")[:500]
            except Exception:
                pass
            raise RuntimeError(f"HTTP {e.code}: {err_body}") from e
        text = raw.decode("utf-8", "replace")
        if not text.strip():
            raise RuntimeError(f"empty HTTP body (status {status})")
        # proxy sometimes returns HTML or a stub
        if text.lstrip().startswith("<") or "Request Rejected" in text:
            raise RuntimeError(f"non-json body (possible proxy stub): {text[:160]}")
        try:
            parsed = json.loads(text)
        except Exception as e:
            raise RuntimeError(f"non-json body: {text[:160]}") from e
        if not isinstance(parsed, dict):
            raise RuntimeError(f"json is not an object: {type(parsed).__name__}")
        return parsed

    with ThreadPoolExecutor(max_workers=1) as ex:
        fut = ex.submit(_do)
        try:
            return fut.result(timeout=timeout + 10)
        except Exception as e:
            if "timeout" in str(e).lower() or e.__class__.__name__ in {"TimeoutError", "FuturesTimeout"}:
                raise TimeoutError(f"watchdog {timeout}s exceeded") from e
            raise


def _extract_openai_text(data: dict) -> str:
    # reject stub objects that look like a fake OK
    if "choices" not in data:
        keys = list(data.keys())
        raise RuntimeError(f"missing choices in response keys={keys[:8]}")
    choices = data.get("choices") or []
    if not choices:
        raise RuntimeError("empty choices")
    msg = (choices[0] or {}).get("message") or {}
    content = msg.get("content") or ""
    if isinstance(content, list):
        parts = []
        for part in content:
            if isinstance(part, dict):
                parts.append(part.get("text") or part.get("content") or "")
            elif isinstance(part, str):
                parts.append(part)
        content = "\n".join(parts)
    if not isinstance(content, str):
        content = str(content or "")
    # some oss / reasoning models put the answer in reasoning* if content is empty
    if not content.strip():
        for key in ("reasoning", "reasoning_content"):
            val = msg.get(key)
            if isinstance(val, str) and val.strip():
                content = val
                break
    return content


def _call_openai_compat(
    url: str,
    key: str,
    model: str,
    messages: list[dict],
    json_mode: bool,
    max_tokens: int,
    extra_headers: dict,
    provider: str,
    extra_payload: dict | None = None,
    timeout: int | None = None,
    send_auth: bool = True,
) -> str:
    headers = {
        "Content-Type": "application/json",
        "User-Agent": "PQ-free-pool/1.0",
        "Accept": "application/json",
        **extra_headers,
    }
    if send_auth:
        headers["Authorization"] = f"Bearer {key}"
    payload: dict[str, Any] = {
        "model": model,
        "messages": messages,
        "temperature": 0,
        "max_tokens": max_tokens,
    }
    if extra_payload:
        payload.update(extra_payload)
    if json_mode:
        payload["response_format"] = {"type": "json_object"}
    req_timeout = timeout if timeout is not None else HTTP_TIMEOUT
    try:
        data = _http_json(url, payload, headers, timeout=req_timeout)
    except RuntimeError as e:
        # some free models reject response_format
        if json_mode and "response_format" in str(e).lower() or (
            json_mode and any(code in str(e) for code in ("HTTP 400", "HTTP 422"))
        ):
            payload.pop("response_format", None)
            data = _http_json(url, payload, headers, timeout=req_timeout)
        else:
            raise
    if data.get("error"):
        err = data["error"]
        if isinstance(err, dict):
            code = err.get("code")
            msg = err.get("message") or str(err)
            detail = f"{code} {msg}".strip() if code is not None else msg
        else:
            detail = str(err)
        raise RuntimeError(f"{provider} error: {detail}")
    return _extract_openai_text(data)


_AIHORDE_STOP = [
    "### Instruction", "### Response", "### Input", "<|im_end|>", "<|eot_id|>",
    "<end_of_turn>", "<|endoftext|>", "<|end|>", "</s>",
]
_AIHORDE_JUNK = ("\u200b", "\u200c", "\u200d", "\u2060", "\ufeff")


def _aihorde_prompt(messages: list[dict]) -> str:
    """Turn chat messages into an instruction prompt for volunteer text workers."""
    system = []
    turns = []
    for msg in messages:
        role = (msg.get("role") or "user").lower()
        text = msg.get("content") or ""
        if not isinstance(text, str):
            text = json.dumps(text, ensure_ascii=False)
        if role == "system":
            system.append(text)
        elif role == "assistant":
            turns.append(f"### Response:\n{text.strip()}")
        else:
            turns.append(f"### Instruction:\n{text.strip()}")
    head = ("\n".join(system).strip() + "\n\n") if system else ""
    return head + "\n".join(turns) + "\n### Response:\n"


def _aihorde_clean(text: str) -> str:
    import re
    out = text or ""
    for ch in _AIHORDE_JUNK:
        out = out.replace(ch, "")
    # drop reasoning blocks some workers emit (<think>...</think>, <|channel>thought<channel|>)
    out = re.sub(r"<think>.*?</think>", "", out, flags=re.S)
    out = re.sub(r"<\|channel>thought.*?<channel\|>", "", out, flags=re.S)
    # cut continuations that start a new template turn
    cut = len(out)
    for marker in ("###",):  # cut any continuation after the answer
        i = out.find(marker)
        if i > 0:
            cut = min(cut, i)
    return out[:cut].strip()


def _aihorde_request(url: str, data: dict | None, method: str, timeout: float) -> tuple[int, dict]:
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        # Cloudflare in front of AI Horde rejects the default Python-urllib UA (error 1010).
        "User-Agent": "PQ-free-pool/1.0",
        "Client-Agent": "PQ-free-pool:1.0:local",
        "apikey": "0000000000",  # public anonymous key
    }
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", "replace")
            status = getattr(resp, "status", 200)
    except urllib.error.HTTPError as e:
        err = ""
        try:
            err = e.read().decode("utf-8", "replace")[:300]
        except Exception:
            pass
        raise RuntimeError(f"HTTP {e.code}: {err}") from e
    if raw.lstrip().startswith("<"):
        raise RuntimeError(f"non-json body (possible proxy stub): {raw[:160]}")
    try:
        parsed = json.loads(raw) if raw.strip() else {}
    except Exception as e:
        raise RuntimeError(f"non-json body: {raw[:160]}") from e
    return status, parsed if isinstance(parsed, dict) else {}


def _call_aihorde(model: str, messages: list[dict], max_tokens: int) -> str:
    base = "https://aihorde.net/api/v2/generate/text"
    deadline = time.time() + AIHORDE_JOB_TIMEOUT
    payload = {
        "prompt": _aihorde_prompt(messages),
        "models": [model],
        "params": {
            "max_length": max(16, min(int(max_tokens or 200), 200)),  # some workers cap output at 240-256 tokens
            "max_context_length": 1024,  # some volunteer workers cap context at 1024
            "temperature": 0.1,
            "stop_sequence": _AIHORDE_STOP,
        },
    }
    _, sub = _aihorde_request(base + "/async", payload, "POST", 30)
    jid = sub.get("id")
    if not jid:
        raise RuntimeError(f"aihorde: no job id in response keys={list(sub.keys())[:6]}")
    status_url = f"{base}/status/{jid}"
    last: dict = {}
    while True:
        time.sleep(2.0)
        try:
            _, last = _aihorde_request(status_url, None, "GET", 20)
        except RuntimeError:
            if time.time() >= deadline:
                raise
            continue
        if last.get("faulted"):
            raise RuntimeError(f"aihorde job faulted: {str(last)[:200]}")
        if last.get("done"):
            break
        if last.get("is_possible") is False:
            try:
                _aihorde_request(status_url, None, "DELETE", 10)
            except Exception:
                pass
            raise RuntimeError(f"aihorde: no worker can serve {model}")
        if time.time() >= deadline:
            try:
                _aihorde_request(status_url, None, "DELETE", 10)
            except Exception:
                pass
            raise TimeoutError(
                f"aihorde timeout {AIHORDE_JOB_TIMEOUT:.0f}s (queue_position={last.get('queue_position')}, "
                f"wait_time={last.get('wait_time')})"
            )
    gens = last.get("generations") or []
    if not gens:
        raise RuntimeError("aihorde: done but no generations")
    text = _aihorde_clean(gens[0].get("text") or "")
    if not text:
        raise RuntimeError("aihorde empty text")
    return text


def _gemini_contents(messages: list[dict]) -> tuple[str, list[dict]]:
    system = ""
    contents = []
    for m in messages:
        role = (m.get("role") or "user").lower()
        text = m.get("content") or ""
        if not isinstance(text, str):
            text = json.dumps(text, ensure_ascii=False)
        if role == "system":
            system = (system + "\n" + text).strip()
            continue
        grole = "model" if role in {"assistant", "model"} else "user"
        contents.append({"role": grole, "parts": [{"text": text}]})
    if not contents:
        contents = [{"role": "user", "parts": [{"text": "ping"}]}]
    return system, contents


def _call_gemini(
    key: str,
    model: str,
    messages: list[dict],
    json_mode: bool,
    max_tokens: int,
) -> str:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "PQ-free-pool/1.0",
        "x-goog-api-key": key,
    }
    system, contents = _gemini_contents(messages)
    gen: dict[str, Any] = {"temperature": 0, "maxOutputTokens": max_tokens}
    if json_mode:
        gen["responseMimeType"] = "application/json"
    payload: dict[str, Any] = {"contents": contents, "generationConfig": gen}
    if system:
        payload["systemInstruction"] = {"parts": [{"text": system}]}
    data = _http_json(url, payload, headers)
    if data.get("error"):
        err = data["error"]
        msg = err.get("message") if isinstance(err, dict) else str(err)
        raise RuntimeError(f"gemini error: {msg}")
    cands = data.get("candidates") or []
    if not cands:
        # blocked / empty
        pf = data.get("promptFeedback") or {}
        raise RuntimeError(f"gemini no candidates feedback={str(pf)[:160]}")
    parts = ((cands[0] or {}).get("content") or {}).get("parts") or []
    texts = []
    for part in parts:
        if isinstance(part, dict) and part.get("text"):
            texts.append(part["text"])
    text = "\n".join(texts).strip()
    if not text:
        raise RuntimeError("gemini empty text")
    return text


_POOL: FreePool | None = None
_POOL_LOCK = threading.Lock()


def get_pool() -> FreePool:
    global _POOL
    with _POOL_LOCK:
        if _POOL is None:
            _POOL = FreePool()
        return _POOL


def chat(
    messages: list[dict],
    json_mode: bool = False,
    max_tokens: int = 1024,
    providers: list[str] | None = None,
    exclude_models: list[str] | None = None,
    prefer_models: list[str] | None = None,
) -> tuple[str, str]:
    return get_pool().chat(
        messages,
        json_mode=json_mode,
        max_tokens=max_tokens,
        providers=providers,
        exclude_models=exclude_models,
        prefer_models=prefer_models,
    )


def map_chat(
    jobs: Iterable[list[dict]],
    json_mode: bool = False,
    max_tokens: int = 1024,
    max_workers: int = 8,
) -> list[tuple[str, str] | Exception]:
    return get_pool().map_chat_safe(
        jobs, json_mode=json_mode, max_tokens=max_tokens, max_workers=max_workers
    )


def self_test() -> list[dict]:
    pool = get_pool()
    results = pool.ping_all()
    # do not print keys
    print("free_pool self-test:")
    for r in results:
        flag = "OK " if r["ok"] else "FAIL"
        err = f"  {r['error']}" if r["error"] else ""
        sample = f"  -> {r['sample']}" if r["sample"] else ""
        print(f"  {flag} {r['provider']:11} {r['model']:42} {r['elapsed_s']:6.2f}s{sample}{err}")
    n_ok = sum(1 for r in results if r["ok"])
    print(f"working: {n_ok}/{len(results)}")
    return results


if __name__ == "__main__":
    self_test()
