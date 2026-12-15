---
name: desk-incident-response
description: >-
  Use when PumpGrok hits a dangerous failure mode and must fail closed and
  escalate early.
---
When this skill is used, read `/workspace/pumpgrok/skills/desk-incident-response/SKILL.md` and follow it exactly.

Canonical file: `/workspace/pumpgrok/skills/desk-incident-response/SKILL.md`
Desk repo: `/workspace/pumpgrok`
Working directory: `/home/box/trading-desk` (`PUMPGROK_DESK`)

Fail closed. Never auto-retry an unknown send. Never handle private keys.
