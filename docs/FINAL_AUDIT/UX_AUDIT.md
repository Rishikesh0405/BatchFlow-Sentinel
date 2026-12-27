# UX audit

## Interface reviewed

The app is a single-page incident desk in `web/src/App.tsx`, with a dark/light theme, incident list, KPI cards, selected incident details, timeline, rule checks, evidence library, pipeline dependency stages, AI investigation, safe next checks, and a simulated approval/retry proposal. Sidebar controls scroll to sections; they are not separate routed screens or independently loaded pipeline/evidence pages.

The supplied screenshot shows a clean dark incident investigation view and a rendered Gemini result for Flash-Lite with the evidence-reference validation label. This is useful evidence of the UI success path. The screenshot is attached in conversation, not stored as a repository artifact. The local browser server was not running during this audit, so the audit did not independently inspect live rendered states.

Two further user-provided desktop screenshots show the light-theme incident desk at different scroll positions. They visibly cover the selected incident/table, pipeline stages, deterministic summary, evidence timeline, rule checks, safe next checks, simulated approval wording, synthetic evidence library, and “NO RECOVERY EXECUTOR.” They support the claim that these UI sections render together in the user's browser. They do not demonstrate that file/job data is live, that the AI provider is currently connected, or that an approval executes an action. The images remain conversation attachments and are not checked into the repository.

## Strengths

- Selected incident has clear priority, status, workflow and UTC timestamps.
- Deterministic summary and “Root cause not established” make uncertainty visible.
- Evidence timeline, rules, file expectation, stages, and safe checks are separated.
- AI success shows provider/model and validation indicator; AI failure retains deterministic view.
- Loading, API error, empty incident, disconnected AI, and approval request feedback states exist in code.
- Theme preference persists in local storage; CSS includes desktop/tablet/mobile breakpoints.
- The failed-job KPI says “Not reported” because no feed exists.

## Usability and accessibility gaps

1. The main incident panel is long and dense; the evidence and rule detail require substantial scrolling. A compact summary plus progressively expanded evidence would improve triage speed.
2. Sidebar “Pipelines” and “Evidence library” are in-page scroll actions, but selection/active navigation state remains mostly incident-centric; users may expect real route content.
3. KPI cards describe one incident fixture. Their labels can look like global service-health metrics without the nearby caveat being noticed. Add an explicit scope marker such as “demo scenario” in the dashboard context.
4. The UI does not expose search/filter because only one incident exists. This is fine for scope but should not be marketed as a full incident desk capability.
5. AI summary text itself lacks per-sentence evidence IDs even though typed claims list IDs. Users can over-trust the summary if it sounds factual.
6. `min-width: 375px` means viewports narrower than 375px can horizontally overflow. Responsive behavior below this width is not supported.
7. Automated frontend tests cover six primary interactions but do not test keyboard navigation, screen reader announcements, responsive breakpoints, or contrast.
8. No explicit browser E2E or manual accessibility report is checked in. Focus-visible behavior and actual mobile layout were not verified in this audit.
9. The AI call can wait across timeout/retry windows; there is no cancel action or frontend request timeout indicator beyond “Investigating…”.

## Recommended focused improvements

- Keep the existing visual direction; prioritize clarity and accurate scope labels rather than a redesign.
- Add a short evidence-backed claim summary with clickable evidence references and separate sections for facts, hypotheses, unknowns, and recommendations.
- Add a compact evidence disclosure/anchor navigation and clear “scenario data” labeling.
- Test keyboard focus, accessible names, status announcements, contrast, and widths 320/375/768/1280 in a browser.
- After implementing frontend request cancellation/timeout, test that late or aborted requests do not overwrite newer state.

## Acceptance criteria

- Keyboard-only user can reach all actions and see focus position.
- Screen reader announces loading, API failure, AI failure, and AI success state changes.
- At 320px and above, no essential content/action is clipped; at desktop widths, investigation columns remain readable.
- Every AI fact can be traced from claim to evidence without relying only on the summary paragraph.
- Fixture-derived KPIs have visible source/scope context.
