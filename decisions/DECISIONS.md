# Decision log

The important decisions and choices made for the Post-quantum migration tracker, and why. How to add an entry, and how the numbers work, is in [README.md](README.md).

Each entry says who decided:

- **the maintainer**: the maintainer chose it, often from a list of options;
- **assistant default, accepted**: the assistant proposed it as a default and the maintainer approved it, usually when approving a plan;
- **assistant, under delegated authority**: the assistant ruled on it during a build run, under the roles the maintainer had delegated.

"First plan, Dn" points to the decision table of the first version of the project plan (2026-12-09). "Plan Dn" points to the later versions (from 2026-12-10), whose numbers this log keeps.

<!-- toc -->

- [Scope and audience](#scope-and-audience)
  - [D64 — One view of who migrates what (2026-12-09)](#d64--one-view-of-who-migrates-what-2026-12-09)
  - [D65 — Categories at launch (2026-12-09)](#d65--categories-at-launch-2026-12-09)
  - [D66 — Reader sections: lessons, algorithm pages, gaps (2026-12-09)](#d66--reader-sections-lessons-algorithm-pages-gaps-2026-12-09)
  - [D67 — English, written for a public audience (2026-12-09)](#d67--english-written-for-a-public-audience-2026-12-09)
  - [D68 — Disclaimer on every page (2026-12-09)](#d68--disclaimer-on-every-page-2026-12-09)
  - [D69 — An X-account graph, with an Accounts page (2026-12-09)](#d69--an-x-account-graph-with-an-accounts-page-2026-12-09)
  - [D1 — Phase 2 built from the maintainer's feedback (2026-12-10)](#d1--phase-2-built-from-the-maintainers-feedback-2026-12-10)
  - [D13 — Title "Post-quantum migration tracker" (2026-12-10)](#d13--title-post-quantum-migration-tracker-2026-12-10)
  - [D15 — Corrections invited on X (2026-12-10)](#d15--corrections-invited-on-x-2026-12-10)
  - [D51 — No Accounts page (2026-12-11)](#d51--no-accounts-page-2026-12-11)
  - [D70 — Repository renamed post-quantum-migration (2026-12-11)](#d70--repository-renamed-post-quantum-migration-2026-12-11)
  - [D127 — Five Guidance rows: Singapore, China, US federal, international (2026-12-14)](#d127--five-guidance-rows-singapore-china-us-federal-international-2026-12-14)
  - [D128 — New bridge families: Bitcoin, committee, IBC and zk-rollup bridges (2026-12-14)](#d128--new-bridge-families-bitcoin-committee-ibc-and-zk-rollup-bridges-2026-12-14)
  - [D174 — Terms of use page, licences and the "Glossary" name (2026-12-15)](#d174--terms-of-use-page-licences-and-the-glossary-name-2026-12-15)
  - [D191 — A proposal whose post-quantum part is unspecified is not given a row (2026-12-17)](#d191--a-proposal-whose-post-quantum-part-is-unspecified-is-not-given-a-row-2026-12-17)
  - [D193 — The Guidance page carries no check date, for now (2026-12-17)](#d193--the-guidance-page-carries-no-check-date-for-now-2026-12-17)
  - [D197 — Two quantum-hardware vendors the plan named are not in the roadmap table, for different reasons (2026-12-17)](#d197--two-quantum-hardware-vendors-the-plan-named-are-not-in-the-roadmap-table-for-different-reasons-2026-12-17)
  - [D202 — What plan #73 shipped (2026-12-17)](#d202--what-plan-73-shipped-2026-12-17)
  - [D203 — The Node upgrades page groups by chain, and a scheduled step can lead it (2026-12-17)](#d203--the-node-upgrades-page-groups-by-chain-and-a-scheduled-step-can-lead-it-2026-12-17)
  - [D222 — A page dated by the build says so, instead of promising dates that are still ahead (2026-12-18)](#d222--a-page-dated-by-the-build-says-so-instead-of-promising-dates-that-are-still-ahead-2026-12-18)
  - [D236 — "Within 30 days": the imminent few are highlighted, and each says how far off it is (2026-12-18)](#d236--within-30-days-the-imminent-few-are-highlighted-and-each-says-how-far-off-it-is-2026-12-18)
  - [D306 — Germany's BSI gets a Guidance row, built only from BSI's own documents (2026-12-22)](#d306--germanys-bsi-gets-a-guidance-row-built-only-from-bsis-own-documents-2026-12-22)
  - [D322 — The cross-category gaps gain the EIP-7932 and EIP-8052 algorithm-type conflict (2026-12-22)](#d322--the-cross-category-gaps-gain-the-eip-7932-and-eip-8052-algorithm-type-conflict-2026-12-22)
  - [D324 — EIP-8425 gets one sentence on the Ethereum row, because the row already poses the question it answers (2026-12-22)](#d324--eip-8425-gets-one-sentence-on-the-ethereum-row-because-the-row-already-poses-the-question-it-answers-2026-12-22)
  - [D326 — A changelog page in the About menu, rendered from the file itself (2026-12-22)](#d326--a-changelog-page-in-the-about-menu-rendered-from-the-file-itself-2026-12-22)
  - [D357 — What the Oracles category covers, now that one of its rows signs nothing (2026-12-23)](#d357--what-the-oracles-category-covers-now-that-one-of-its-rows-signs-nothing-2026-12-23)
  - [D381 — A chain with more material than a row can hold gets a page of its own, and one page shape serves every such chain (2026-12-24)](#d381--a-chain-with-more-material-than-a-row-can-hold-gets-a-page-of-its-own-and-one-page-shape-serves-every-such-chain-2026-12-24)
  - [D390 — The four migrating chains' pages carry no diagram for now (2026-12-25)](#d390--the-four-migrating-chains-pages-carry-no-diagram-for-now-2026-12-25)
  - [D392 — Abelian, QRL, Zcash and Nervos get their pages, and the row decides each one's sections (2026-12-25)](#d392--abelian-qrl-zcash-and-nervos-get-their-pages-and-the-row-decides-each-ones-sections-2026-12-25)
  - [D404 — Every chain page draws a diagram, and each one is that chain's own (2026-12-25)](#d404--every-chain-page-draws-a-diagram-and-each-one-is-that-chains-own-2026-12-25)
  - [D405 — Ethereum's page takes the registration diagram, not the aggregation one (2026-12-25)](#d405--ethereums-page-takes-the-registration-diagram-not-the-aggregation-one-2026-12-25)
  - [D447 — NaoX and an app on X Layer are left out of Blockchains for now (2026-12-28)](#d447--naox-and-an-app-on-x-layer-are-left-out-of-blockchains-for-now-2026-12-28)
  - [D457 — A GitHub issue form for corrections, linked from the About page alone: a narrow exception to D42 (2026-12-28)](#d457--a-github-issue-form-for-corrections-linked-from-the-about-page-alone-a-narrow-exception-to-d42-2026-12-28)
- [Levels and criteria](#levels-and-criteria)
  - [D334 — Blockchains gets a TLS transport column, written only where a chain has published something (2026-12-23)](#d334--blockchains-gets-a-tls-transport-column-written-only-where-a-chain-has-published-something-2026-12-23)
  - [D296 — A product gets the level for protection its users actually get, and the cell says whose it is (2026-12-22)](#d296--a-product-gets-the-level-for-protection-its-users-actually-get-and-the-cell-says-whose-it-is-2026-12-22)
  - [D71 — The first level scale, and a dated "none" (2026-12-09)](#d71--the-first-level-scale-and-a-dated-none-2026-12-09)
  - [D52 — Levels can be hard to tell apart (2026-12-11)](#d52--levels-can-be-hard-to-tell-apart-2026-12-11)
  - [D56 — How levels are assigned (2026-12-11)](#d56--how-levels-are-assigned-2026-12-11)
  - [D72 — No level changes without the maintainer (2026-12-11)](#d72--no-level-changes-without-the-maintainer-2026-12-11)
  - [D73 — Row audit under the new criteria (2026-12-11)](#d73--row-audit-under-the-new-criteria-2026-12-11)
  - [D74 — A component must be named more narrowly than the product (2026-12-11)](#d74--a-component-must-be-named-more-narrowly-than-the-product-2026-12-11)
  - [D58 — Rollup stage beside the post-quantum levels (2026-12-11)](#d58--rollup-stage-beside-the-post-quantum-levels-2026-12-11)
  - [D61 — Research level (2026-12-12)](#d61--research-level-2026-12-12)
  - [D62 — In production versus live (announced) (2026-12-12)](#d62--in-production-versus-live-announced-2026-12-12)
  - [D75 — First confirmation list for research and production (2026-12-12)](#d75--first-confirmation-list-for-research-and-production-2026-12-12)
  - [D76 — Chains: released tools give live (announced) (2026-12-12)](#d76--chains-released-tools-give-live-announced-2026-12-12)
  - [D77 — A custody arm takes its platform's levels (2026-12-12)](#d77--a-custody-arm-takes-its-platforms-levels-2026-12-12)
  - [D78 — A "none" date is the date of the last search (2026-12-12)](#d78--a-none-date-is-the-date-of-the-last-search-2026-12-12)
  - [D79 — Level answers to the first external review (2026-12-12)](#d79--level-answers-to-the-first-external-review-2026-12-12)
  - [D80 — Partial split into Partly live and Testing (2026-12-13)](#d80--partial-split-into-partly-live-and-testing-2026-12-13)
  - [D81 — Production needs real use; opt-in is enough (2026-12-13)](#d81--production-needs-real-use-opt-in-is-enough-2026-12-13)
  - [D122 — Four levels settled after the expert review (2026-12-13)](#d122--four-levels-settled-after-the-expert-review-2026-12-13)
  - [D123 — How "Dilithium" maps to ML-DSA (2026-12-13)](#d123--how-dilithium-maps-to-ml-dsa-2026-12-13)
  - [D124 — Review points not applied (2026-12-13)](#d124--review-points-not-applied-2026-12-13)
  - [D126 — Levels for smallstep, Slush and Liquid consensus (2026-12-13)](#d126--levels-for-smallstep-slush-and-liquid-consensus-2026-12-13)
  - [D129 — Guidance deadlines say required, proposed or encouraged (2026-12-14)](#d129--guidance-deadlines-say-required-proposed-or-encouraged-2026-12-14)
  - [D130 — What a bridge's "today" column lists (2026-12-14)](#d130--what-a-bridges-today-column-lists-2026-12-14)
  - [D131 — BN254 only after the verifier is read on chain (2026-12-14)](#d131--bn254-only-after-the-verifier-is-read-on-chain-2026-12-14)
  - [D132 — Levels of the new bridge rows (2026-12-14)](#d132--levels-of-the-new-bridge-rows-2026-12-14)
  - [D145 — Taurus's infrastructure cell goes from partly live to planned (2026-12-14)](#d145--tauruss-infrastructure-cell-goes-from-partly-live-to-planned-2026-12-14)
  - [D163 — Provider pages: Keys, Chain support and TLS transport (2026-12-15)](#d163--provider-pages-keys-chain-support-and-tls-transport-2026-12-15)
  - [D164 — Level changes picked after the expert review (2026-12-15)](#d164--level-changes-picked-after-the-expert-review-2026-12-15)
  - [D170 — A vendor's demonstration stays below a customer pilot; Taurus at testing (2026-12-15)](#d170--a-vendors-demonstration-stays-below-a-customer-pilot-taurus-at-testing-2026-12-15)
  - [D171 — Solana stays planned after its 14 December update (2026-12-15)](#d171--solana-stays-planned-after-its-14-december-update-2026-12-15)
  - [D172 — Arc, Circle and CCTP keep their levels after Circle's 14 December targets (2026-12-15)](#d172--arc-circle-and-cctp-keep-their-levels-after-circles-14-december-targets-2026-12-15)
  - [D175 — "Ready for users": a cited checklist beside the level (2026-12-15)](#d175--ready-for-users-a-cited-checklist-beside-the-level-2026-12-15)
  - [D188 — A stronger classical curve is never shown as post-quantum progress (2026-12-17)](#d188--a-stronger-classical-curve-is-never-shown-as-post-quantum-progress-2026-12-17)
  - [D221 — How a "none" channel cell is written when the mechanism is known (2026-12-17)](#d221--how-a-none-channel-cell-is-written-when-the-mechanism-is-known-2026-12-17)
  - [D235 — Level calls on the twelve chains added on 18 December 2026 (2026-12-18)](#d235--level-calls-on-the-twelve-chains-added-on-18-december-2026-2026-12-18)
  - [D247 — The Bitcoin row follows the proposal to Waystone, and keeps the superseded design as dated history (2026-12-18)](#d247--the-bitcoin-row-follows-the-proposal-to-waystone-and-keeps-the-superseded-design-as-dated-history-2026-12-18)
  - [D239 — Nervos stays In production after the call was re-tested on the code (2026-12-18)](#d239--nervos-stays-in-production-after-the-call-was-re-tested-on-the-code-2026-12-18)
  - [D238 — Eight chain rows checked against a missing-announcements report, and the five claims it got wrong (2026-12-18)](#d238--eight-chain-rows-checked-against-a-missing-announcements-report-and-the-five-claims-it-got-wrong-2026-12-18)
  - [D246 — Solana stays planned after edgenet, and the tag is the reason (2026-12-18)](#d246--solana-stays-planned-after-edgenet-and-the-tag-is-the-reason-2026-12-18)
  - [D251 — Avalanche accounts move to testing after Quill, and a searched-absence claim is withdrawn (2026-12-18)](#d251--avalanche-accounts-move-to-testing-after-quill-and-a-searched-absence-claim-is-withdrawn-2026-12-18)
  - [D255 — Sui stays live after the ecosystem recap, because capability is not use (2026-12-18)](#d255--sui-stays-live-after-the-ecosystem-recap-because-capability-is-not-use-2026-12-18)
  - [D270 — BNB Chain's accounts layer moves to Testing on the chain's answer, not the announcement (2026-12-21)](#d270--bnb-chains-accounts-layer-moves-to-testing-on-the-chains-answer-not-the-announcement-2026-12-21)
  - [D271 — Cosmos keeps Testing although Cosmos Labs now says not to enable post-quantum keys (2026-12-21)](#d271--cosmos-keeps-testing-although-cosmos-labs-now-says-not-to-enable-post-quantum-keys-2026-12-21)
  - [D277 — Production on an accounts layer is shown by a dated count of transactions and senders (2026-12-21)](#d277--production-on-an-accounts-layer-is-shown-by-a-dated-count-of-transactions-and-senders-2026-12-21)
  - [D282 — Open access is itself the proof D62 asks for (2026-12-21)](#d282--open-access-is-itself-the-proof-d62-asks-for-2026-12-21)
  - [D283 — Linea's published roadmap moves three cells off "none" (2026-12-21)](#d283--lineas-published-roadmap-moves-three-cells-off-none-2026-12-21)
  - [D284 — The BN254 warning states a conclusion and no argument (2026-12-21)](#d284--the-bn254-warning-states-a-conclusion-and-no-argument-2026-12-21)
  - [D285 — The sBTC peg stays at none; its column grades the signers' keys (2026-12-21)](#d285--the-sbtc-peg-stays-at-none-its-column-grades-the-signers-keys-2026-12-21)
  - [D287 — Production on a consensus layer is shown by the authority keys and a run of sealed blocks (2026-12-21)](#d287--production-on-a-consensus-layer-is-shown-by-the-authority-keys-and-a-run-of-sealed-blocks-2026-12-21)
  - [D288 — Bittensor's consensus layer moves to production (2026-12-21)](#d288--bittensors-consensus-layer-moves-to-production-2026-12-21)
  - [D289 — A chain read that carries a level is a reference, not a commit message (2026-12-21)](#d289--a-chain-read-that-carries-a-level-is-a-reference-not-a-commit-message-2026-12-21)
  - [D327 — Zcash accounts move to in production on a community measurement (2026-12-22)](#d327--zcash-accounts-move-to-in-production-on-a-community-measurement-2026-12-22)
  - [D338 — An upstream roadmap is not a chain's own plan, ruled once for every OP Stack row (2026-12-23)](#d338--an-upstream-roadmap-is-not-a-chains-own-plan-ruled-once-for-every-op-stack-row-2026-12-23)
  - [D448 — A chain that adopts its stack's roadmap in its own words takes that roadmap's level (2026-12-28)](#d448--a-chain-that-adopts-its-stacks-roadmap-in-its-own-words-takes-that-roadmaps-level-2026-12-28)
  - [D460 — A repost or quote by an organisation's main official account corroborates a personal post; the Internet Computer's consensus moves to Planned and its TLS transport to Partly live (2026-12-29)](#d460--a-repost-or-quote-by-an-organisations-main-official-account-corroborates-a-personal-post-the-internet-computers-consensus-moves-to-planned-and-its-tls-transport-to-partly-live-2026-12-29)
  - [D450 — BitGo's keys and transport move to Planned, and Upbit's transport to Live, on their December statements; a move to fresh addresses moves no level (2026-12-28)](#d450--bitgos-keys-and-transport-move-to-planned-and-upbits-transport-to-live-on-their-december-statements-a-move-to-fresh-addresses-moves-no-level-2026-12-28)
  - [D335 — Five consensus cells settled: three move, and two are rewritten without moving (2026-12-23)](#d335--five-consensus-cells-settled-three-move-and-two-are-rewritten-without-moving-2026-12-23)
  - [D333 — A plan that excludes the layer is "not covered", not "no plan" (2026-12-23)](#d333--a-plan-that-excludes-the-layer-is-not-covered-not-no-plan-2026-12-23)
  - [D332 — Six account levels move, and each row says what the level rests on (2026-12-23)](#d332--six-account-levels-move-and-each-row-says-what-the-level-rests-on-2026-12-23)
  - [D328 — Sei consensus moves to planned, and the row says the code lags the specification (2026-12-22)](#d328--sei-consensus-moves-to-planned-and-the-row-says-the-code-lags-the-specification-2026-12-22)
  - [D343 — World Chain is the first partly-live transport cell, and it is the optionality that limits it (2026-12-23)](#d343--world-chain-is-the-first-partly-live-transport-cell-and-it-is-the-optionality-that-limits-it-2026-12-23)
  - [D346 — A chain's own consensus drafts go in the cell even when every one of them is classical (2026-12-23)](#d346--a-chains-own-consensus-drafts-go-in-the-cell-even-when-every-one-of-them-is-classical-2026-12-23)
  - [D349 — A deferral to an undecided upstream is not a plan (2026-12-23)](#d349--a-deferral-to-an-undecided-upstream-is-not-a-plan-2026-12-23)
  - [D350 — Litecoin's accounts stay none, and the gaps say what its plan is (2026-12-23)](#d350--litecoins-accounts-stay-none-and-the-gaps-say-what-its-plan-is-2026-12-23)
  - [D351 — Cronos's accounts move to planned, on Cronos's own evidence (2026-12-23)](#d351--cronoss-accounts-move-to-planned-on-cronoss-own-evidence-2026-12-23)
  - [D352 — The Testing where vocabulary stays at three values, and edgenet is why (2026-12-23)](#d352--the-testing-where-vocabulary-stays-at-three-values-and-edgenet-is-why-2026-12-23)
  - [D363 — Transport is live for IoTeX and THORChain on a change that is merged and in no release (2026-12-23)](#d363--transport-is-live-for-iotex-and-thorchain-on-a-change-that-is-merged-and-in-no-release-2026-12-23)
  - [D365 — Arweave's accounts stay none, although its founder published a direction (2026-12-23)](#d365--arweaves-accounts-stay-none-although-its-founder-published-a-direction-2026-12-23)
  - [D367 — The Bridges THORChain row said the opposite of its own source, and research still stands (2026-12-24)](#d367--the-bridges-thorchain-row-said-the-opposite-of-its-own-source-and-research-still-stands-2026-12-24)
  - [D366 — A classical proof still required beside a hash-based one grades live, not partly-live (2026-12-24)](#d366--a-classical-proof-still-required-beside-a-hash-based-one-grades-live-not-partly-live-2026-12-24)
  - [D368 — XRP Ledger consensus moves to planned, on the project's own site rather than the X post (2026-12-24)](#d368--xrp-ledger-consensus-moves-to-planned-on-the-projects-own-site-rather-than-the-x-post-2026-12-24)
  - [D369 — IoTeX keeps transport live, and the row says the anti-downgrade switch ships off (2026-12-24)](#d369--iotex-keeps-transport-live-and-the-row-says-the-anti-downgrade-switch-ships-off-2026-12-24)
  - [D370 — A bit-count for a proof system says whether it is classical or quantum (2026-12-24)](#d370--a-bit-count-for-a-proof-system-says-whether-it-is-classical-or-quantum-2026-12-24)
  - [D373 — A draft transport proposal with no released client grades planned (2026-12-24)](#d373--a-draft-transport-proposal-with-no-released-client-grades-planned-2026-12-24)
  - [D380 — The Bitcoin row follows Hashcover to Hashstone, and the Accounts level does not move (2026-12-24)](#d380--the-bitcoin-row-follows-hashcover-to-hashstone-and-the-accounts-level-does-not-move-2026-12-24)
  - [D441 — Ethereum's Accounts cell moves to Testing (devnet), on hegota-devnet-0 (2026-12-27)](#d441--ethereums-accounts-cell-moves-to-testing-devnet-on-hegota-devnet-0-2026-12-27)
  - [D446 — Kaspa's Accounts cell moves to Testing (testnet), on Testnet 14 (2026-12-28)](#d446--kaspas-accounts-cell-moves-to-testing-testnet-on-testnet-14-2026-12-28)
  - [D451 — Contract-only support is a tag on the Accounts badge, and "Usable today" is derived from it (2026-12-28)](#d451--contract-only-support-is-a-tag-on-the-accounts-badge-and-usable-today-is-derived-from-it-2026-12-28)
  - [D461 — The via tag is applied to eight Blockchains rows (2026-12-29)](#d461--the-via-tag-is-applied-to-eight-blockchains-rows-2026-12-29)
  - [D452 — Old keys gains an eleventh label, "No migration yet" (2026-12-28)](#d452--old-keys-gains-an-eleventh-label-no-migration-yet-2026-12-28)
  - [D462 — Every Blockchains row except the n/a row must carry an Old keys answer (2026-12-29)](#d462--every-blockchains-row-except-the-na-row-must-carry-an-old-keys-answer-2026-12-29)
  - [D464 — Circle's PQ Registry is named on every chain Circle lists, never as a migration path; Tempo's milestone keeps only the date its sources still agree on (2026-12-29)](#d464--circles-pq-registry-is-named-on-every-chain-circle-lists-never-as-a-migration-path-tempos-milestone-keeps-only-the-date-its-sources-still-agree-on-2026-12-29)
- [Sources and citations](#sources-and-citations)
  - [D294 — A family is not a parameter set, and a certificate is not a product (2026-12-22)](#d294--a-family-is-not-a-parameter-set-and-a-certificate-is-not-a-product-2026-12-22)
  - [D295 — A "used by" link names a row that exists (2026-12-22)](#d295--a-used-by-link-names-a-row-that-exists-2026-12-22)
  - [D82 — Every status cites a source (2026-12-09)](#d82--every-status-cites-a-source-2026-12-09)
  - [D83 — The primary-source rule is tested and kept (2026-12-10)](#d83--the-primary-source-rule-is-tested-and-kept-2026-12-10)
  - [D7 — Standards become links, never a citation (2026-12-10)](#d7--standards-become-links-never-a-citation-2026-12-10)
  - [D10 — Contradictions fixed from primary sources (2026-12-10)](#d10--contradictions-fixed-from-primary-sources-2026-12-10)
  - [D16 — Pages that forbid copying are cited live (2026-12-10)](#d16--pages-that-forbid-copying-are-cited-live-2026-12-10)
  - [D27 — Sources only, no hypotheses of our own (2026-12-11)](#d27--sources-only-no-hypotheses-of-our-own-2026-12-11)
  - [D39 — Uncited takeaways: one choice per item (2026-12-11)](#d39--uncited-takeaways-one-choice-per-item-2026-12-11)
  - [D84 — Cite the best reference, with alternative links (2026-12-11)](#d84--cite-the-best-reference-with-alternative-links-2026-12-11)
  - [D85 — X-post references name the handle (2026-12-11)](#d85--x-post-references-name-the-handle-2026-12-11)
  - [D54 — Schemes and parameters follow each row's sources (2026-12-11)](#d54--schemes-and-parameters-follow-each-rows-sources-2026-12-11)
  - [D57 — Other trackers listed, not used as sources (2026-12-11)](#d57--other-trackers-listed-not-used-as-sources-2026-12-11)
  - [D187 — Alchemy's post-quantum readiness page joins the other trackers (2026-12-15)](#d187--alchemys-post-quantum-readiness-page-joins-the-other-trackers-2026-12-15)
  - [D353 — A fifth tracker joins the list, and no entry carries a third party's count (2026-12-23)](#d353--a-fifth-tracker-joins-the-list-and-no-entry-carries-a-third-partys-count-2026-12-23)
  - [D444 — The home page no longer points to other trackers (2026-12-27)](#d444--the-home-page-no-longer-points-to-other-trackers-2026-12-27)
  - [D59 — The current classical scheme is cited (2026-12-11)](#d59--the-current-classical-scheme-is-cited-2026-12-11)
  - [D63 — Rows from the project's own sources, not aggregators (2026-12-12)](#d63--rows-from-the-projects-own-sources-not-aggregators-2026-12-12)
  - [D120 — Code references point to a commit, with lines (2026-12-13)](#d120--code-references-point-to-a-commit-with-lines-2026-12-13)
  - [D133 — On-chain reads as sources (2026-12-14)](#d133--on-chain-reads-as-sources-2026-12-14)
  - [D134 — Singapore's sources (2026-12-14)](#d134--singapores-sources-2026-12-14)
  - [D135 — XDC Innovation Labs is cited by its own name (2026-12-14)](#d135--xdc-innovation-labs-is-cited-by-its-own-name-2026-12-14)
  - [D136 — Ronin's row follows its blog, not its docs (2026-12-14)](#d136--ronins-row-follows-its-blog-not-its-docs-2026-12-14)
  - [D137 — Avalanche Bridge and cbBTC cite their pages as links (2026-12-14)](#d137--avalanche-bridge-and-cbbtc-cite-their-pages-as-links-2026-12-14)
  - [D146 — ECDLP LIVE on the assumptions page (2026-12-14)](#d146--ecdlp-live-on-the-assumptions-page-2026-12-14)
  - [D159 — Contract code on Sourcify, values read from a node (2026-12-14)](#d159--contract-code-on-sourcify-values-read-from-a-node-2026-12-14)
  - [D160 — Review findings partly applied or left out (2026-12-14)](#d160--review-findings-partly-applied-or-left-out-2026-12-14)
  - [D165 — Expert review of the split and the upgrade paths (2026-12-15)](#d165--expert-review-of-the-split-and-the-upgrade-paths-2026-12-15)
  - [D166 — Posts on X read through a public mirror (2026-12-15)](#d166--posts-on-x-read-through-a-public-mirror-2026-12-15)
  - [D173 — Circle's whitepaper cited from the PDF itself (2026-12-15)](#d173--circles-whitepaper-cited-from-the-pdf-itself-2026-12-15)
  - [D176 — A dated strip of standards on the Algorithms page (2026-12-15)](#d176--a-dated-strip-of-standards-on-the-algorithms-page-2026-12-15)
  - [D177 — Two cryptography reviews in plan #72 (2026-12-15)](#d177--two-cryptography-reviews-in-plan-72-2026-12-15)
  - [D189 — Where a source enumerates its own exposure, the row carries every item (2026-12-17)](#d189--where-a-source-enumerates-its-own-exposure-the-row-carries-every-item-2026-12-17)
  - [D195 — Every GitHub reference names a commit, whatever its kind (2026-12-17)](#d195--every-github-reference-names-a-commit-whatever-its-kind-2026-12-17)
  - [D199 — A height fixed by a specification, plus a dated reading of the chain, satisfies M4 (2026-12-17)](#d199--a-height-fixed-by-a-specification-plus-a-dated-reading-of-the-chain-satisfies-m4-2026-12-17)
  - [D220 — A reference's date is not evidence that a row was re-checked (2026-12-17)](#d220--a-references-date-is-not-evidence-that-a-row-was-re-checked-2026-12-17)
  - [D237 — A standard's number may carry the document's own title, quoted (2026-12-18)](#d237--a-standards-number-may-carry-the-documents-own-title-quoted-2026-12-18)
  - [D253 — A dated absence may not be republished without re-checking it (2026-12-18)](#d253--a-dated-absence-may-not-be-republished-without-re-checking-it-2026-12-18)
  - [D256 — Every reference id is padded to four digits, and the files are kept in id order (2026-12-19)](#d256--every-reference-id-is-padded-to-four-digits-and-the-files-are-kept-in-id-order-2026-12-19)
  - [D252 — Reference ids sort by their number, not by their text (2026-12-18)](#d252--reference-ids-sort-by-their-number-not-by-their-text-2026-12-18)
  - [D257 — Signature-free consensus research is recorded on the Stellar and Aptos rows, and moves neither level (2026-12-19)](#d257--signature-free-consensus-research-is-recorded-on-the-stellar-and-aptos-rows-and-moves-neither-level-2026-12-19)
  - [D259 — A source with no publication date of its own says "undated" (2026-12-19)](#d259--a-source-with-no-publication-date-of-its-own-says-undated-2026-12-19)
  - [D273 — A proposal id is spelled the way its own project spells it (2026-12-21)](#d273--a-proposal-id-is-spelled-the-way-its-own-project-spells-it-2026-12-21)
  - [D274 — Live means available by the provider's own code; use has to be shown separately (2026-12-21)](#d274--live-means-available-by-the-providers-own-code-use-has-to-be-shown-separately-2026-12-21)
  - [D275 — A scheme is listed when a network can use it, not when the code defines it (2026-12-21)](#d275--a-scheme-is-listed-when-a-network-can-use-it-not-when-the-code-defines-it-2026-12-21)
  - [D272 — Cardano's post-quantum work is placed outside every scheduled hard fork, and that is not a downgrade (2026-12-21)](#d272--cardanos-post-quantum-work-is-placed-outside-every-scheduled-hard-fork-and-that-is-not-a-downgrade-2026-12-21)
  - [D265 — Four of seven post-quantum sources of 19-21 December were recorded as nothing, and why (2026-12-21)](#d265--four-of-seven-post-quantum-sources-of-19-21-december-were-recorded-as-nothing-and-why-2026-12-21)
  - [D266 — Solana's consensus safety and Algorand's ML-DSA, and what each rests on (2026-12-21)](#d266--solanas-consensus-safety-and-algorands-ml-dsa-and-what-each-rests-on-2026-12-21)
  - [D267 — A trapped-ion control paper of July 2024 is out of scope, not a reading-list item (2026-12-21)](#d267--a-trapped-ion-control-paper-of-july-2024-is-out-of-scope-not-a-reading-list-item-2026-12-21)
  - [D268 — A chain's level is read from the chain, not from its announcement (2026-12-21)](#d268--a-chains-level-is-read-from-the-chain-not-from-its-announcement-2026-12-21)
  - [D276 — "Not stated" cites the source that was read (2026-12-21)](#d276--not-stated-cites-the-source-that-was-read-2026-12-21)
  - [D278 — Where a project's documentation and its roadmap disagree about today, the documentation wins (2026-12-21)](#d278--where-a-projects-documentation-and-its-roadmap-disagree-about-today-the-documentation-wins-2026-12-21)
  - [D279 — A project's newsletter is an official roadmap source (2026-12-21)](#d279--a-projects-newsletter-is-an-official-roadmap-source-2026-12-21)
  - [D305 — The Algorithms intro gives the candidate count with its date, and narrows "uses" to production (2026-12-22)](#d305--the-algorithms-intro-gives-the-candidate-count-with-its-date-and-narrows-uses-to-production-2026-12-22)
  - [D307 — Rejected: the claim that IR 8547 treats 112-bit algorithms differently from 128-bit ones (2026-12-22)](#d307--rejected-the-claim-that-ir-8547-treats-112-bit-algorithms-differently-from-128-bit-ones-2026-12-22)
  - [D311 — USDC's contract is cited at a pinned commit, because Sourcify has no copy and Blockscout's is a stub (2026-12-22)](#d311--usdcs-contract-is-cited-at-a-pinned-commit-because-sourcify-has-no-copy-and-blockscouts-is-a-stub-2026-12-22)
  - [D312 — Findings of the stablecoins review left out, and why (2026-12-22)](#d312--findings-of-the-stablecoins-review-left-out-and-why-2026-12-22)
  - [D317 — A competing tracker is cited for its own author's plans, never for its assessments (2026-12-22)](#d317--a-competing-tracker-is-cited-for-its-own-authors-plans-never-for-its-assessments-2026-12-22)
  - [D320 — A standard's own author line is published text, so a reference may name it (2026-12-22)](#d320--a-standards-own-author-line-is-published-text-so-a-reference-may-name-it-2026-12-22)
  - [D323 — No leanSPHINCS figure is taken from ERC-8373's profile extension (2026-12-22)](#d323--no-leansphincs-figure-is-taken-from-erc-8373s-profile-extension-2026-12-22)
  - [D329 — A curve change between pairing-based families is not a post-quantum plan (2026-12-22)](#d329--a-curve-change-between-pairing-based-families-is-not-a-post-quantum-plan-2026-12-22)
  - [D330 — A company channel is the organisation speaking; a personal account needs corroboration (2026-12-23)](#d330--a-company-channel-is-the-organisation-speaking-a-personal-account-needs-corroboration-2026-12-23)
  - [D331 — An absence check reads the project's own blog and its own X account before it reports nothing (2026-12-23)](#d331--an-absence-check-reads-the-projects-own-blog-and-its-own-x-account-before-it-reports-nothing-2026-12-23)
  - [D336 — A claim sourced only to its authors' summary of the objections cites the objections too (2026-12-23)](#d336--a-claim-sourced-only-to-its-authors-summary-of-the-objections-cites-the-objections-too-2026-12-23)
  - [D337 — Four supplementary standards enter the registry without a page naming them (2026-12-23)](#d337--four-supplementary-standards-enter-the-registry-without-a-page-naming-them-2026-12-23)
  - [D340 — Stored RFCs are the text version, except where a figure would be lost (2026-12-23)](#d340--stored-rfcs-are-the-text-version-except-where-a-figure-would-be-lost-2026-12-23)
  - [D341 — A source retired upstream is kept, and the cell is rewritten in the past tense around it (2026-12-23)](#d341--a-source-retired-upstream-is-kept-and-the-cell-is-rewritten-in-the-past-tense-around-it-2026-12-23)
  - [D342 — SP 800-57 Part 1 Rev. 5 and SP 800-230 enter the registry, each verified at its CSRC page (2026-12-23)](#d342--sp-800-57-part-1-rev-5-and-sp-800-230-enter-the-registry-each-verified-at-its-csrc-page-2026-12-23)
  - [D345 — An author is named; a person whose post is the evidence is described by role (2026-12-23)](#d345--an-author-is-named-a-person-whose-post-is-the-evidence-is-described-by-role-2026-12-23)
  - [D347 — A retired source says so in its own title, for these three references only (2026-12-23)](#d347--a-retired-source-says-so-in-its-own-title-for-these-three-references-only-2026-12-23)
  - [D348 — An AI-authored research note is cited only where it is the primary source for itself (2026-12-23)](#d348--an-ai-authored-research-note-is-cited-only-where-it-is-the-primary-source-for-itself-2026-12-23)
  - [D359 — When a project's documentation and its own contract disagree, the row says both (2026-12-23)](#d359--when-a-projects-documentation-and-its-own-contract-disagree-the-row-says-both-2026-12-23)
  - [D360 — The oracle draft's claims that did not reach the data, and why (2026-12-23)](#d360--the-oracle-drafts-claims-that-did-not-reach-the-data-and-why-2026-12-23)
  - [D364 — Three scheme claims resting on a competing tracker alone are not written (2026-12-23)](#d364--three-scheme-claims-resting-on-a-competing-tracker-alone-are-not-written-2026-12-23)
  - [D374 — A project's own benchmark figures are published, with the cluster and the missing report named (2026-12-24)](#d374--a-projects-own-benchmark-figures-are-published-with-the-cluster-and-the-missing-report-named-2026-12-24)
  - [D375 — Two published Solana facts corrected, and the row now says that a merge is not an acceptance (2026-12-24)](#d375--two-published-solana-facts-corrected-and-the-row-now-says-that-a-merge-is-not-an-acceptance-2026-12-24)
  - [D377 — NIST's 2030 and 2035 dates say whom they bind, on the five pages where a reader could read them onto a chain (2026-12-24)](#d377--nists-2030-and-2035-dates-say-whom-they-bind-on-the-five-pages-where-a-reader-could-read-them-onto-a-chain-2026-12-24)
  - [D382 — A dedicated chain page derives every figure and may state none (2026-12-24)](#d382--a-dedicated-chain-page-derives-every-figure-and-may-state-none-2026-12-24)
  - [D384 — The Bitcoin row states the two designs' BIP and implementation status symmetrically (2026-12-24)](#d384--the-bitcoin-row-states-the-two-designs-bip-and-implementation-status-symmetrically-2026-12-24)
  - [D385 — Both proposals' draft specifications are stored, and one of them cannot be a submodule (2026-12-24)](#d385--both-proposals-draft-specifications-are-stored-and-one-of-them-cannot-be-a-submodule-2026-12-24)
  - [D386 — Stonehedge and Freestone are real, published, and smaller than the two designs (2026-12-24)](#d386--stonehedge-and-freestone-are-real-published-and-smaller-than-the-two-designs-2026-12-24)
  - [D387 — The leaf-version 0xc2 collision: two encodings, and a numbered BIP that already holds it (2026-12-25)](#d387--the-leaf-version-0xc2-collision-two-encodings-and-a-numbered-bip-that-already-holds-it-2026-12-25)
  - [D389 — A chain page's prose frames the question its section asks, and never says where the chain stands (2026-12-25)](#d389--a-chain-pages-prose-frames-the-question-its-section-asks-and-never-says-where-the-chain-stands-2026-12-25)
  - [D393 — A repository path that cites code is not the naming of a private individual (2026-12-25)](#d393--a-repository-path-that-cites-code-is-not-the-naming-of-a-private-individual-2026-12-25)
  - [D418 — A figure of a design that was passed over says so in its own caption (2026-12-25)](#d418--a-figure-of-a-design-that-was-passed-over-says-so-in-its-own-caption-2026-12-25)
  - [D417 — The registration figure said 72 bytes where EIP-8483 says 80, and one claim in it is older still (2026-12-25)](#d417--the-registration-figure-said-72-bytes-where-eip-8483-says-80-and-one-claim-in-it-is-older-still-2026-12-25)
  - [D419 — The 0x02-only rule is corrected in all three places, and the consequence it carried survives it (2026-12-25)](#d419--the-0x02-only-rule-is-corrected-in-all-three-places-and-the-consequence-it-carried-survives-it-2026-12-25)
  - [D420 — A reference records that its source carries no revision date (2026-12-25)](#d420--a-reference-records-that-its-source-carries-no-revision-date-2026-12-25)
  - [D467 — A security firm's incident report may be cited on the affected row, named and attributed; Bittensor's proof-based migration incident is recorded (2026-12-30)](#d467--a-security-firms-incident-report-may-be-cited-on-the-affected-row-named-and-attributed-bittensors-proof-based-migration-incident-is-recorded-2026-12-30)
- [Data and categories](#data-and-categories)
  - [D299 — The exposed-keys page counts addresses, and says that one key set can stand behind several (2026-12-22)](#d299--the-exposed-keys-page-counts-addresses-and-says-that-one-key-set-can-stand-behind-several-2026-12-22)
  - [D300 — The exposure file stores all 100 addresses, not only the exposed (2026-12-22)](#d300--the-exposure-file-stores-all-100-addresses-not-only-the-exposed-2026-12-22)
  - [D301 — The exposure figures are refreshed at each snapshot, with no time series (2026-12-22)](#d301--the-exposure-figures-are-refreshed-at-each-snapshot-with-no-time-series-2026-12-22)
  - [D302 — The early-P2PK range stays ours, and an unreproducible figure is not cited (2026-12-22)](#d302--the-early-p2pk-range-stays-ours-and-an-unreproducible-figure-is-not-cited-2026-12-22)
  - [D303 — No "keys to break" column on the exposed-keys page (2026-12-22)](#d303--no-keys-to-break-column-on-the-exposed-keys-page-2026-12-22)
  - [D298 — The Wrapped assets table asks about both key sets (2026-12-22)](#d298--the-wrapped-assets-table-asks-about-both-key-sets-2026-12-22)
  - [D297 — A "scheduled" node upgrade needs something named, not only a dated aim (2026-12-22)](#d297--a-scheduled-node-upgrade-needs-something-named-not-only-a-dated-aim-2026-12-22)
  - [D293 — A software wallet may carry an upgrade path (2026-12-22)](#d293--a-software-wallet-may-carry-an-upgrade-path-2026-12-22)
  - [D291 — The Oracles page grades first-party data providers, not messaging layers (2026-12-22)](#d291--the-oracles-page-grades-first-party-data-providers-not-messaging-layers-2026-12-22)
  - [D262 — A node upgrade's version links to the release it names, wherever the project publishes it (2026-12-19)](#d262--a-node-upgrades-version-links-to-the-release-it-names-wherever-the-project-publishes-it-2026-12-19)
  - [D263 — RGB joins Bitcoin layers, and a Bitcoin layer need not be a chain (2026-12-19)](#d263--rgb-joins-bitcoin-layers-and-a-bitcoin-layer-need-not-be-a-chain-2026-12-19)
  - [D261 — CDN and edge becomes a category, with a country column and a customer-action column (2026-12-19)](#d261--cdn-and-edge-becomes-a-category-with-a-country-column-and-a-customer-action-column-2026-12-19)
  - [D260 — Staking providers become a category of their own (2026-12-19)](#d260--staking-providers-become-a-category-of-their-own-2026-12-19)
  - [D5 — Market-cap order from CoinMarketCap, the rank only (2026-12-10)](#d5--market-cap-order-from-coinmarketcap-the-rank-only-2026-12-10)
  - [D8 — Algorithm families described (2026-12-10)](#d8--algorithm-families-described-2026-12-10)
  - [D9 — Security research on each algorithm page (2026-12-10)](#d9--security-research-on-each-algorithm-page-2026-12-10)
  - [D11 — New entities from primary sources (2026-12-10)](#d11--new-entities-from-primary-sources-2026-12-10)
  - [D11b — The top 50 chains (2026-12-10)](#d11b--the-top-50-chains-2026-12-10)
  - [D12 — A Smart-contract wallets category (2026-12-10)](#d12--a-smart-contract-wallets-category-2026-12-10)
  - [D24 — The ranking comes last (2026-12-10)](#d24--the-ranking-comes-last-2026-12-10)
  - [D28 — The rank script lives outside the repository (2026-12-11)](#d28--the-rank-script-lives-outside-the-repository-2026-12-11)
  - [D29 — A page on what the classical schemes rest on (2026-12-11)](#d29--a-page-on-what-the-classical-schemes-rest-on-2026-12-11)
  - [D31 — A Privacy protocols category (2026-12-11)](#d31--a-privacy-protocols-category-2026-12-11)
  - [D33 — Security firms: references, no page (2026-12-11)](#d33--security-firms-references-no-page-2026-12-11)
  - [D34 — A Quantum computers page (2026-12-11)](#d34--a-quantum-computers-page-2026-12-11)
  - [D36 — Timeline periods (2026-12-11)](#d36--timeline-periods-2026-12-11)
  - [D37 — Signature sizes compared (2026-12-11)](#d37--signature-sizes-compared-2026-12-11)
  - [D41 — Infrastructure and Chain support columns (2026-12-11)](#d41--infrastructure-and-chain-support-columns-2026-12-11)
  - [D43 — A Centralised exchanges category (2026-12-11)](#d43--a-centralised-exchanges-category-2026-12-11)
  - [D44 — Exchanges chosen from DefiLlama's CEX list (2026-12-11)](#d44--exchanges-chosen-from-defillamas-cex-list-2026-12-11)
  - [D45 — Coinbase in both categories (2026-12-11)](#d45--coinbase-in-both-categories-2026-12-11)
  - [D47 — Custody split into three categories (2026-12-11)](#d47--custody-split-into-three-categories-2026-12-11)
  - [D48 — Secure enclaves and secure elements (2026-12-11)](#d48--secure-enclaves-and-secure-elements-2026-12-11)
  - [D49 — Custody depends on post-quantum HSMs and MPC (2026-12-11)](#d49--custody-depends-on-post-quantum-hsms-and-mpc-2026-12-11)
  - [D53 — What each algorithm is used for (2026-12-11)](#d53--what-each-algorithm-is-used-for-2026-12-11)
  - [D86 — Hong Kong guidance (2026-12-11)](#d86--hong-kong-guidance-2026-12-11)
  - [D87 — Entries added at the maintainer's request (2026-12-11)](#d87--entries-added-at-the-maintainers-request-2026-12-11)
  - [D88 — TEE as a key technology (2026-12-12)](#d88--tee-as-a-key-technology-2026-12-12)
  - [D89 — Permissioned ledgers; Canton stays on Blockchains (2026-12-12)](#d89--permissioned-ledgers-canton-stays-on-blockchains-2026-12-12)
  - [D90 — Staking, new chains and gaps from the first external review (2026-12-12)](#d90--staking-new-chains-and-gaps-from-the-first-external-review-2026-12-12)
  - [D91 — Second external review: data points (2026-12-13)](#d91--second-external-review-data-points-2026-12-13)
  - [D108 — HSM, KMS and custodian rows from the second review (2026-12-13)](#d108--hsm-kms-and-custodian-rows-from-the-second-review-2026-12-13)
  - [D112 — The HSM page lists only providers of an HSM (2026-12-13)](#d112--the-hsm-page-lists-only-providers-of-an-hsm-2026-12-13)
  - [D113 — A page for software key management and PKI (2026-12-13)](#d113--a-page-for-software-key-management-and-pki-2026-12-13)
  - [D109 — Two corrections found while checking the review's sources (2026-12-13)](#d109--two-corrections-found-while-checking-the-reviews-sources-2026-12-13)
  - [D116 — Abelian and Aptos rows corrected from their code and proposals (2026-12-13)](#d116--abelian-and-aptos-rows-corrected-from-their-code-and-proposals-2026-12-13)
  - [D110 — RedJubjub and RedPallas join the closed list of algorithms (2026-12-13)](#d110--redjubjub-and-redpallas-join-the-closed-list-of-algorithms-2026-12-13)
  - [D111 — A row with no checked channel leaves the field out (2026-12-13)](#d111--a-row-with-no-checked-channel-leaves-the-field-out-2026-12-13)
  - [D117 — A Bitcoin layers page (2026-12-13)](#d117--a-bitcoin-layers-page-2026-12-13)
  - [D118 — Coverage from the second review: 24 chains, six custodians, the admin-keys gap (2026-12-13)](#d118--coverage-from-the-second-review-24-chains-six-custodians-the-admin-keys-gap-2026-12-13)
  - [D119 — Starknet rows corrected from its code and docs (2026-12-13)](#d119--starknet-rows-corrected-from-its-code-and-docs-2026-12-13)
  - [D125 — Two rows on Privacy protocols: Seal and the STRK20 pool (2026-12-13)](#d125--two-rows-on-privacy-protocols-seal-and-the-strk20-pool-2026-12-13)
  - [D138 — ecdsa-p384 joins the closed list of algorithms (2026-12-14)](#d138--ecdsa-p384-joins-the-closed-list-of-algorithms-2026-12-14)
  - [D139 — Base Azul updates three pages together (2026-12-14)](#d139--base-azul-updates-three-pages-together-2026-12-14)
  - [D140 — Lineth's "lattice-based" claim gets a caveat (2026-12-14)](#d140--lineths-lattice-based-claim-gets-a-caveat-2026-12-14)
  - [D141 — Bridge gaps and the admin-keys examples (2026-12-14)](#d141--bridge-gaps-and-the-admin-keys-examples-2026-12-14)
  - [D153 — Milestones start with their date (2026-12-14)](#d153--milestones-start-with-their-date-2026-12-14)
  - [D154 — Hardware wallets: coin keys first, eight new devices (2026-12-14)](#d154--hardware-wallets-coin-keys-first-eight-new-devices-2026-12-14)
  - [D155 — Staking: ten new protocols (2026-12-14)](#d155--staking-ten-new-protocols-2026-12-14)
  - [D156 — A Wrapped assets page (2026-12-14)](#d156--a-wrapped-assets-page-2026-12-14)
  - [D157 — Chain rows: Dash, Robinhood Chain and Aster; Dogecoin at research (2026-12-14)](#d157--chain-rows-dash-robinhood-chain-and-aster-dogecoin-at-research-2026-12-14)
  - [D158 — Q-Proof and the Bitcoin consensus wording (2026-12-14)](#d158--q-proof-and-the-bitcoin-consensus-wording-2026-12-14)
  - [D167 — Upgrade paths on chain rows (2026-12-15)](#d167--upgrade-paths-on-chain-rows-2026-12-15)
  - [D168 — Rows and fields left out in plan #71 (2026-12-15)](#d168--rows-and-fields-left-out-in-plan-71-2026-12-15)
  - [D178 — Four timeline topics, and busy months split by topic (2026-12-15)](#d178--four-timeline-topics-and-busy-months-split-by-topic-2026-12-15)
  - [D185 — Silence Laboratories' chain support at planned after its Canton demonstration (2026-12-15)](#d185--silence-laboratories-chain-support-at-planned-after-its-canton-demonstration-2026-12-15)
  - [D190 — Exposure a project inherits from a component it does not control is named as such (2026-12-17)](#d190--exposure-a-project-inherits-from-a-component-it-does-not-control-is-named-as-such-2026-12-17)
  - [D194 — A row names the schemes in use once its code is cited, not before (2026-12-17)](#d194--a-row-names-the-schemes-in-use-once-its-code-is-cited-not-before-2026-12-17)
  - [D226 — A channel that was checked and found not to exist says so (2026-12-18)](#d226--a-channel-that-was-checked-and-found-not-to-exist-says-so-2026-12-18)
  - [D234 — Twelve priority chains added, and the four claims that had to be checked first (2026-12-18)](#d234--twelve-priority-chains-added-and-the-four-claims-that-had-to-be-checked-first-2026-12-18)
  - [D258 — Bitcoin's exposed public keys are a page with its own data file, not a category, and no row names an owner (2026-12-19)](#d258--bitcoins-exposed-public-keys-are-a-page-with-its-own-data-file-not-a-category-and-no-row-names-an-owner-2026-12-19)
  - [D280 — Old keys are labelled with ten unranked answers, not a graded level (2026-12-21)](#d280--old-keys-are-labelled-with-ten-unranked-answers-not-a-graded-level-2026-12-21)
  - [D281 — Every row with a published path answers the old-keys question (2026-12-21)](#d281--every-row-with-a-published-path-answers-the-old-keys-question-2026-12-21)
  - [D310 — Who can upgrade a smart account is prose in its row, not a column or a layer (2026-12-22)](#d310--who-can-upgrade-a-smart-account-is-prose-in-its-row-not-a-column-or-a-layer-2026-12-22)
  - [D316 — Vector at Testing and Squads at Planned, and Smart-contract wallets is their home (2026-12-22)](#d316--vector-at-testing-and-squads-at-planned-and-smart-contract-wallets-is-their-home-2026-12-22)
  - [D318 — The Arc post-quantum account has one row, on Custody, and other pages link to it (2026-12-22)](#d318--the-arc-post-quantum-account-has-one-row-on-custody-and-other-pages-link-to-it-2026-12-22)
  - [D319 — On Stablecoin issuers the Arc pilot is a page-level pointer, not a Circle detail (2026-12-22)](#d319--on-stablecoin-issuers-the-arc-pilot-is-a-page-level-pointer-not-a-circle-detail-2026-12-22)
  - [D313 — Stablecoin issuers shows "Signatures today" from one sourced row (2026-12-22)](#d313--stablecoin-issuers-shows-signatures-today-from-one-sourced-row-2026-12-22)
  - [D314 — The Paxos row names the four tokens its own text names (2026-12-22)](#d314--the-paxos-row-names-the-four-tokens-its-own-text-names-2026-12-22)
  - [D315 — A USDC permit that cannot expire is a gap; an EIP-3009 authorisation is guidance (2026-12-22)](#d315--a-usdc-permit-that-cannot-expire-is-a-gap-an-eip-3009-authorisation-is-guidance-2026-12-22)
  - [D356 — Six oracles join the page, five of them with no plan (2026-12-23)](#d356--six-oracles-join-the-page-five-of-them-with-no-plan-2026-12-23)
  - [D358 — Flare FTSO gets a row of its own, because it grades different keys from Flare's chain row (2026-12-23)](#d358--flare-ftso-gets-a-row-of-its-own-because-it-grades-different-keys-from-flares-chain-row-2026-12-23)
  - [D362 — Eleven chains join the Blockchains page, five of them because an absence check finally had somewhere to look (2026-12-23)](#d362--eleven-chains-join-the-blockchains-page-five-of-them-because-an-absence-check-finally-had-somewhere-to-look-2026-12-23)
  - [D372 — HashKey's custody business is deliberately not graded, although its announcement is already cited (2026-12-24)](#d372--hashkeys-custody-business-is-deliberately-not-graded-although-its-announcement-is-already-cited-2026-12-24)
  - [D371 — The Rank column filled to 66 rows, and what a blank rank means (2026-12-24)](#d371--the-rank-column-filled-to-66-rows-and-what-a-blank-rank-means-2026-12-24)
  - [D376 — [alloc] init's Bitcoin work is deliberately not a row, and what would change that (2026-12-24)](#d376--alloc-inits-bitcoin-work-is-deliberately-not-a-row-and-what-would-change-that-2026-12-24)
  - [D388 — lattice-other, so that a chain graded production can name the scheme it signs with (2026-12-25)](#d388--lattice-other-so-that-a-chain-graded-production-can-name-the-scheme-it-signs-with-2026-12-25)
  - [D428 — "Keys that never move" becomes a prose field, as every other prose field already is (2026-12-25)](#d428--keys-that-never-move-becomes-a-prose-field-as-every-other-prose-field-already-is-2026-12-25)
  - [D429 — Six cells were past the rule, not the three that were past the ceiling (2026-12-25)](#d429--six-cells-were-past-the-rule-not-the-three-that-were-past-the-ceiling-2026-12-25)
  - [D430 — Ethereum's answer is restored to the wording the word limit had taken (2026-12-25)](#d430--ethereums-answer-is-restored-to-the-wording-the-word-limit-had-taken-2026-12-25)
  - [D431 — Glamsterdam is on Ethereum's path as dated timeline context, at a level that denies it is progress (2026-12-25)](#d431--glamsterdam-is-on-ethereums-path-as-dated-timeline-context-at-a-level-that-denies-it-is-progress-2026-12-25)
  - [D434 — Yubico's post-quantum beta is for a new YubiKey, so the YubiHSM 2 stays at none, and the YubiKey gets no row in an existing category (2026-12-27)](#d434--yubicos-post-quantum-beta-is-for-a-new-yubikey-so-the-yubihsm-2-stays-at-none-and-the-yubikey-gets-no-row-in-an-existing-category-2026-12-27)
  - [D435 — Nine news items of 23 to 27 December: six rows updated, no level moved, and X Layer read on its own chain (2026-12-27)](#d435--nine-news-items-of-23-to-27-december-six-rows-updated-no-level-moved-and-x-layer-read-on-its-own-chain-2026-12-27)
  - [D436 — X Layer gets a Blockchains row, at Partly live for accounts, and its old keys are "Not stated" (2026-12-27)](#d436--x-layer-gets-a-blockchains-row-at-partly-live-for-accounts-and-its-old-keys-are-not-stated-2026-12-27)
  - [D437 — "SHRINCS Explained" is cited on the SHRINCS algorithm page, beside BIP 363 (2026-12-27)](#d437--shrincs-explained-is-cited-on-the-shrincs-algorithm-page-beside-bip-363-2026-12-27)
  - [D438 — A written review of the Bitcoin page, applied where its primary source confirms it (2026-12-27)](#d438--a-written-review-of-the-bitcoin-page-applied-where-its-primary-source-confirms-it-2026-12-27)
  - [D440 — A written review of the Ethereum page, applied where its primary source confirms it (2026-12-27)](#d440--a-written-review-of-the-ethereum-page-applied-where-its-primary-source-confirms-it-2026-12-27)
  - [D442 — Passkey authenticators get a category of their own, under Wallets, rating the authenticator alone (2026-12-27)](#d442--passkey-authenticators-get-a-category-of-their-own-under-wallets-rating-the-authenticator-alone-2026-12-27)
  - [D443 — An upgrade path can say who ordered its steps, where no single body published them (2026-12-27)](#d443--an-upgrade-path-can-say-who-ordered-its-steps-where-no-single-body-published-them-2026-12-27)
  - [D449 — The exposed-keys comparison says what each network-wide count measures, and the DefiLlama row keeps its 17 December figure (2026-12-28)](#d449--the-exposed-keys-comparison-says-what-each-network-wide-count-measures-and-the-defillama-row-keeps-its-17-december-figure-2026-12-28)
  - [D466 — Ethereum's 29 December fork reorder is applied: Heze and Izar come before Bogotá, the frame-transaction fork (2026-12-30)](#d466--ethereums-29-december-fork-reorder-is-applied-heze-and-izar-come-before-bogotá-the-frame-transaction-fork-2026-12-30)
- [Design, accessibility and theme](#design-accessibility-and-theme)
  - [D292 — A category may name its own "signatures today" column (2026-12-22)](#d292--a-category-may-name-its-own-signatures-today-column-2026-12-22)
  - [D92 — A status is a shape and a word, never colour alone (2026-12-09)](#d92--a-status-is-a-shape-and-a-word-never-colour-alone-2026-12-09)
  - [D93 — "?" help as a native popover (2026-12-09)](#d93---help-as-a-native-popover-2026-12-09)
  - [D94 — Author links as plain links (2026-12-09)](#d94--author-links-as-plain-links-2026-12-09)
  - [D3 — A search page (2026-12-10)](#d3--a-search-page-2026-12-10)
  - [D4 — Sortable tables (2026-12-10)](#d4--sortable-tables-2026-12-10)
  - [D6 — Links to other sites open in a new tab (2026-12-10)](#d6--links-to-other-sites-open-in-a-new-tab-2026-12-10)
  - [D14 — Plain layout, checked for colour blindness (2026-12-10)](#d14--plain-layout-checked-for-colour-blindness-2026-12-10)
  - [D20 — Logo and favicon (2026-12-10)](#d20--logo-and-favicon-2026-12-10)
  - [D42 — The footer links the author's GitHub profile (2026-12-11)](#d42--the-footer-links-the-authors-github-profile-2026-12-11)
  - [D46 — Social links stay text, no logos (2026-12-11)](#d46--social-links-stay-text-no-logos-2026-12-11)
  - [D55 — Diagrams as static SVG (2026-12-11)](#d55--diagrams-as-static-svg-2026-12-11)
  - [D60 — Short paragraphs, everywhere (2026-12-11)](#d60--short-paragraphs-everywhere-2026-12-11)
  - [D95 — An optional theme menu (2026-12-13)](#d95--an-optional-theme-menu-2026-12-13)
  - [D114 — "Show only" buttons above the Blockchains table (2026-12-13)](#d114--show-only-buttons-above-the-blockchains-table-2026-12-13)
  - [D144 — Gaps may hold bullets; long reference links wrap on phones (2026-12-14)](#d144--gaps-may-hold-bullets-long-reference-links-wrap-on-phones-2026-12-14)
  - [D147 — Short lines on long cells (2026-12-14)](#d147--short-lines-on-long-cells-2026-12-14)
  - [D148 — Level summary and four colour bands (2026-12-14)](#d148--level-summary-and-four-colour-bands-2026-12-14)
  - [D149 — Phone cards, a filter box and links back to the table (2026-12-14)](#d149--phone-cards-a-filter-box-and-links-back-to-the-table-2026-12-14)
  - [D150 — No sticky table header (2026-12-14)](#d150--no-sticky-table-header-2026-12-14)
  - [D151 — Size charts on the Algorithms page (2026-12-14)](#d151--size-charts-on-the-algorithms-page-2026-12-14)
  - [D152 — Readability items left out (2026-12-14)](#d152--readability-items-left-out-2026-12-14)
  - [D162 — Wide tables reachable by keyboard; an accessibility scan before publishing (2026-12-15)](#d162--wide-tables-reachable-by-keyboard-an-accessibility-scan-before-publishing-2026-12-15)
  - [D179 — A Categories menu, a breadcrumb and a grouped home page (2026-12-15)](#d179--a-categories-menu-a-breadcrumb-and-a-grouped-home-page-2026-12-15)
  - [D180 — Charts made by the build (2026-12-15)](#d180--charts-made-by-the-build-2026-12-15)
  - [D181 — A forgiving row filter (2026-12-15)](#d181--a-forgiving-row-filter-2026-12-15)
  - [D186 — The header logo links to the home page (2026-12-15)](#d186--the-header-logo-links-to-the-home-page-2026-12-15)
  - [D192 — The standards strip keeps short date labels, and this is why (2026-12-17)](#d192--the-standards-strip-keeps-short-date-labels-and-this-is-why-2026-12-17)
  - [D196 — The category one-liner is written, not derived (2026-12-17)](#d196--the-category-one-liner-is-written-not-derived-2026-12-17)
  - [D198 — Adjacent reference markers are separated to meet the 24 px target rule (2026-12-17)](#d198--adjacent-reference-markers-are-separated-to-meet-the-24-px-target-rule-2026-12-17)
  - [D200 — A robots.txt is shipped, even though crawlers read it only at a host's root (2026-12-17)](#d200--a-robotstxt-is-shipped-even-though-crawlers-read-it-only-at-a-hosts-root-2026-12-17)
  - [D201 — The Quantum page is no longer "tables only" (2026-12-17)](#d201--the-quantum-page-is-no-longer-tables-only-2026-12-17)
  - [D204 — The filter box's layout shift is not fixed in plan #73, and why (2026-12-17)](#d204--the-filter-boxs-layout-shift-is-not-fixed-in-plan-73-and-why-2026-12-17)
  - [D205 — Zcash's accounts level is "live", not "partly live", because no use is cited (2026-12-17)](#d205--zcashs-accounts-level-is-live-not-partly-live-because-no-use-is-cited-2026-12-17)
  - [D206 — A ZIP reader is a third-party source, whatever it reproduces (2026-12-17)](#d206--a-zip-reader-is-a-third-party-source-whatever-it-reproduces-2026-12-17)
  - [D207 — The header's section panels are popovers, not folds (2026-12-17)](#d207--the-headers-section-panels-are-popovers-not-folds-2026-12-17)
  - [D208 — The accent is deep teal, and blue is left to the charts (2026-12-17)](#d208--the-accent-is-deep-teal-and-blue-is-left-to-the-charts-2026-12-17)
  - [D209 — The reference markers read the muted grey (2026-12-17)](#d209--the-reference-markers-read-the-muted-grey-2026-12-17)
  - [D210 — The legend is the key to the charts: each level carries its texture (2026-12-17)](#d210--the-legend-is-the-key-to-the-charts-each-level-carries-its-texture-2026-12-17)
  - [D211 — The home page carries the legend (2026-12-17)](#d211--the-home-page-carries-the-legend-2026-12-17)
  - [D212 — The phone menu is a drawer, one item a row, every row 44 px (2026-12-17)](#d212--the-phone-menu-is-a-drawer-one-item-a-row-every-row-44-px-2026-12-17)
  - [D217 — One Categories tab, five columns (2026-12-17)](#d217--one-categories-tab-five-columns-2026-12-17)
  - [D225 — On a phone a panel is part of the menu, not a card over it (2026-12-18)](#d225--on-a-phone-a-panel-is-part-of-the-menu-not-a-card-over-it-2026-12-18)
  - [D218 — Four parts of the mega-menu mockup are not built (2026-12-17)](#d218--four-parts-of-the-mega-menu-mockup-are-not-built-2026-12-17)
  - [D223 — The Standards dates strip is a chart with an axis, and no mark is ever hidden (2026-12-18)](#d223--the-standards-dates-strip-is-a-chart-with-an-axis-and-no-mark-is-ever-hidden-2026-12-18)
  - [D224 — A size-chart bar is a share of its row, not a drawing scaled to fit it (2026-12-18)](#d224--a-size-chart-bar-is-a-share-of-its-row-not-a-drawing-scaled-to-fit-it-2026-12-18)
  - [D227 — The accent is blue again, and a non-colour cue is what keeps it safe (2026-12-18)](#d227--the-accent-is-blue-again-and-a-non-colour-cue-is-what-keeps-it-safe-2026-12-18)
  - [D228 — A search field in the header of every page (2026-12-18)](#d228--a-search-field-in-the-header-of-every-page-2026-12-18)
  - [D230 — "/" puts the cursor in the search field, and Ctrl/⌘+K does not (2026-12-18)](#d230---puts-the-cursor-in-the-search-field-and-ctrlk-does-not-2026-12-18)
  - [D233 — The Categories panel ends with a row out to the whole table (2026-12-18)](#d233--the-categories-panel-ends-with-a-row-out-to-the-whole-table-2026-12-18)
  - [D241 — The overview chart's numbers filter the table under it (2026-12-18)](#d241--the-overview-charts-numbers-filter-the-table-under-it-2026-12-18)
  - [D242 — Rows of a status table are separated by 2 px, the separation a phone already has (2026-12-18)](#d242--rows-of-a-status-table-are-separated-by-2-px-the-separation-a-phone-already-has-2026-12-18)
  - [D243 — A milestone cell carries the same word budget as a layer cell (2026-12-18)](#d243--a-milestone-cell-carries-the-same-word-budget-as-a-layer-cell-2026-12-18)
  - [D244 — The table heading sticks from 80 rem, and a browser check holds the clip that lets it (2026-12-18)](#d244--the-table-heading-sticks-from-80-rem-and-a-browser-check-holds-the-clip-that-lets-it-2026-12-18)
  - [D245 — The filter boxes reserve their own height on a page the script has marked (2026-12-18)](#d245--the-filter-boxes-reserve-their-own-height-on-a-page-the-script-has-marked-2026-12-18)
  - [D269 — A figure that dates itself is still wrong if it illustrates a superseded design (2026-12-21)](#d269--a-figure-that-dates-itself-is-still-wrong-if-it-illustrates-a-superseded-design-2026-12-21)
  - [D286 — A "details" link appears only where there is something to read (2026-12-21)](#d286--a-details-link-appears-only-where-there-is-something-to-read-2026-12-21)
  - [D290 — The imminent-dates band widens to three months rather than vanishing (2026-12-22)](#d290--the-imminent-dates-band-widens-to-three-months-rather-than-vanishing-2026-12-22)
  - [D304 — A power of two is written 2^n, not as a superscript (2026-12-22)](#d304--a-power-of-two-is-written-2n-not-as-a-superscript-2026-12-22)
  - [D321 — A busy month of the Timeline is grouped by day, not by topic, and this is not a calendar (2026-12-22)](#d321--a-busy-month-of-the-timeline-is-grouped-by-day-not-by-topic-and-this-is-not-a-calendar-2026-12-22)
  - [D378 — A row's name opens its details, and the project's website is cited there (2026-12-24)](#d378--a-rows-name-opens-its-details-and-the-projects-website-is-cited-there-2026-12-24)
  - [D383 — A dedicated chain page lives under chains/, and the row's details are how a reader reaches it (2026-12-24)](#d383--a-dedicated-chain-page-lives-under-chains-and-the-rows-details-are-how-a-reader-reaches-it-2026-12-24)
  - [D391 — The "Ready for users" checklist is drawn on a chain's own page as well, and the badge is not (2026-12-25)](#d391--the-ready-for-users-checklist-is-drawn-on-a-chains-own-page-as-well-and-the-badge-is-not-2026-12-25)
  - [D406 — A chain diagram's boxes carry the role palette's border, not its fill alone (2026-12-25)](#d406--a-chain-diagrams-boxes-carry-the-role-palettes-border-not-its-fill-alone-2026-12-25)
  - [D416 — The last two figures that carried their role in the fill are redrawn, and one named figure never had the defect (2026-12-25)](#d416--the-last-two-figures-that-carried-their-role-in-the-fill-are-redrawn-and-one-named-figure-never-had-the-defect-2026-12-25)
  - [D394 — The home page's stacked chart becomes a wall of one square per entry (2026-12-25)](#d394--the-home-pages-stacked-chart-becomes-a-wall-of-one-square-per-entry-2026-12-25)
  - [D395 — The "No plan" band splits into two home totals (2026-12-25)](#d395--the-no-plan-band-splits-into-two-home-totals-2026-12-25)
  - [D396 — Refused: the search field leaves the header for the home page (2026-12-25)](#d396--refused-the-search-field-leaves-the-header-for-the-home-page-2026-12-25)
  - [D397 — A category page puts its rows before its figures (2026-12-25)](#d397--a-category-page-puts-its-rows-before-its-figures-2026-12-25)
  - [D398 — A category page shows its rows as a list beside one row's details (2026-12-25)](#d398--a-category-page-shows-its-rows-as-a-list-beside-one-rows-details-2026-12-25)
  - [D399 — Refused: a page's sources fold behind a click (2026-12-25)](#d399--refused-a-pages-sources-fold-behind-a-click-2026-12-25)
  - [D400 — The site serves its own subset of Archivo, renamed, on headings only (2026-12-25)](#d400--the-site-serves-its-own-subset-of-archivo-renamed-on-headings-only-2026-12-25)
  - [D401 — The squares' palette, and the edge on a pale fill (2026-12-25)](#d401--the-squares-palette-and-the-edge-on-a-pale-fill-2026-12-25)
  - [D402 — The status wall is one tab stop per line (2026-12-25)](#d402--the-status-wall-is-one-tab-stop-per-line-2026-12-25)
  - [D403 — Refused: a "Show only" button per level per layer on every category page (2026-12-25)](#d403--refused-a-show-only-button-per-level-per-layer-on-every-category-page-2026-12-25)
  - [D412 — The home counts table names its rowgroups instead of heading them (2026-12-25)](#d412--the-home-counts-table-names-its-rowgroups-instead-of-heading-them-2026-12-25)
  - [D413 — The switch says how many columns the full table adds (2026-12-25)](#d413--the-switch-says-how-many-columns-the-full-table-adds-2026-12-25)
  - [D414 — The filter hint says a match can sit in a folded column (2026-12-25)](#d414--the-filter-hint-says-a-match-can-sit-in-a-folded-column-2026-12-25)
  - [D463 — On phones the level filters fold under "Filter by level", the filter hint is one sentence, and Stacks keeps "Both keys sign" (2026-12-29)](#d463--on-phones-the-level-filters-fold-under-filter-by-level-the-filter-hint-is-one-sentence-and-stacks-keeps-both-keys-sign-2026-12-29)
  - [D415 — The chosen view lives in the address and nowhere else (2026-12-25)](#d415--the-chosen-view-lives-in-the-address-and-nowhere-else-2026-12-25)
  - [D423 — Refused: the home <h1> asks the question instead of naming the site (2026-12-25)](#d423--refused-the-home-h1-asks-the-question-instead-of-naming-the-site-2026-12-25)
  - [D432 — Every extra column is marked folded where it is built (2026-12-25)](#d432--every-extra-column-is-marked-folded-where-it-is-built-2026-12-25)
  - [D453 — Each row says when it was checked, and the rows can be sorted by it (2026-12-28)](#d453--each-row-says-when-it-was-checked-and-the-rows-can-be-sorted-by-it-2026-12-28)
  - [D454 — The top-ten list moves below the Blockchains table, folded (2026-12-28)](#d454--the-top-ten-list-moves-below-the-blockchains-table-folded-2026-12-28)
  - [D455 — Every Blockchains Accounts and Consensus cell carries a short line (2026-12-28)](#d455--every-blockchains-accounts-and-consensus-cell-carries-a-short-line-2026-12-28)
- [Privacy and security of the site](#privacy-and-security-of-the-site)
  - [D229 — The search field's words go in the fragment, and no security header is weakened (2026-12-18)](#d229--the-search-fields-words-go-in-the-fragment-and-no-security-header-is-weakened-2026-12-18)
  - [D96 — Privacy by construction (2026-12-09)](#d96--privacy-by-construction-2026-12-09)
  - [D2 — One small local script (2026-12-10)](#d2--one-small-local-script-2026-12-10)
  - [D40 — No new request from new pages (2026-12-11)](#d40--no-new-request-from-new-pages-2026-12-11)
- [Build, tests and publishing](#build-tests-and-publishing)
  - [D407 — The diagram source folder holds .puml only (2026-12-25)](#d407--the-diagram-source-folder-holds-puml-only-2026-12-25)
  - [D308 — What the quantum chart admits: error-corrected, or distance 4 (2026-12-22)](#d308--what-the-quantum-chart-admits-error-corrected-or-distance-4-2026-12-22)
  - [D309 — A decision reference says which log it means (2026-12-22)](#d309--a-decision-reference-says-which-log-it-means-2026-12-22)
  - [D97 — A Python standard-library generator, docs/ committed (2026-12-09)](#d97--a-python-standard-library-generator-docs-committed-2026-12-09)
  - [D98 — Hosting, and outward actions confirmed one by one (2026-12-09)](#d98--hosting-and-outward-actions-confirmed-one-by-one-2026-12-09)
  - [D99 — The data contract (2026-12-09)](#d99--the-data-contract-2026-12-09)
  - [D100 — Freshness and how to update (2026-12-09)](#d100--freshness-and-how-to-update-2026-12-09)
  - [D101 — How the site is tested (2026-12-09)](#d101--how-the-site-is-tested-2026-12-09)
  - [D102 — Drafts stay out of git (2026-12-09)](#d102--drafts-stay-out-of-git-2026-12-09)
  - [D19 — docs/ rebuilt as the last commit before a push (2026-12-10)](#d19--docs-rebuilt-as-the-last-commit-before-a-push-2026-12-10)
  - [D103 — Ranks built locally, published only inside docs/ (2026-12-10)](#d103--ranks-built-locally-published-only-inside-docs-2026-12-10)
  - [D104 — This decision log (2026-12-13)](#d104--this-decision-log-2026-12-13)
  - [D115 — A sitemap for search engines, written by the build (2026-12-13)](#d115--a-sitemap-for-search-engines-written-by-the-build-2026-12-13)
  - [D121 — The MPC gap test checks the gap's words, not the levels (2026-12-13)](#d121--the-mpc-gap-test-checks-the-gaps-words-not-the-levels-2026-12-13)
  - [D231 — The Glossary's no-script test reads the page's content, not the whole document (2026-12-18)](#d231--the-glossarys-no-script-test-reads-the-pages-content-not-the-whole-document-2026-12-18)
  - [D232 — Browser acceptance tests live in the repository, as tests/pw/ (2026-12-18)](#d232--browser-acceptance-tests-live-in-the-repository-as-testspw-2026-12-18)
  - [D254 — A conflict under docs/ is resolved by rebuilding, never by hand (2026-12-18)](#d254--a-conflict-under-docs-is-resolved-by-rebuilding-never-by-hand-2026-12-18)
  - [D325 — What a version of this project is, and what earns a changelog entry (2026-12-22)](#d325--what-a-version-of-this-project-is-and-what-earns-a-changelog-entry-2026-12-22)
  - [D339 — What each check can see, written down because three of them were confused in one day (2026-12-23)](#d339--what-each-check-can-see-written-down-because-three-of-them-were-confused-in-one-day-2026-12-23)
  - [D344 — The changelog's one-line test governs, and its four conditions are instances of it (2026-12-23)](#d344--the-changelogs-one-line-test-governs-and-its-four-conditions-are-instances-of-it-2026-12-23)
  - [D354 — A superseded figure on a published page earns a patch release, not a wait (2026-12-23)](#d354--a-superseded-figure-on-a-published-page-earns-a-patch-release-not-a-wait-2026-12-23)
  - [D355 — A row's summary is not a source, and a row that contradicts itself is fixed at once (2026-12-23)](#d355--a-rows-summary-is-not-a-source-and-a-row-that-contradicts-itself-is-fixed-at-once-2026-12-23)
  - [D361 — A row's params takes no glossary marker, and no check can see the braces (2026-12-23)](#d361--a-rows-params-takes-no-glossary-marker-and-no-check-can-see-the-braces-2026-12-23)
  - [D379 — A version is written v0.3.0, in the file and on the page (2026-12-24)](#d379--a-version-is-written-v030-in-the-file-and-on-the-page-2026-12-24)
  - [D408 — Each release names the commit it shipped at (2026-12-25)](#d408--each-release-names-the-commit-it-shipped-at-2026-12-25)
  - [D409 — The unreleased section carries no commit (2026-12-25)](#d409--the-unreleased-section-carries-no-commit-2026-12-25)
  - [D410 — The commit is the short hash, as plain text and not a link (2026-12-25)](#d410--the-commit-is-the-short-hash-as-plain-text-and-not-a-link-2026-12-25)
  - [D411 — v0.1.0 names the last commit of 22 December, and its line says that is a state and not a cut (2026-12-25)](#d411--v010-names-the-last-commit-of-22-december-and-its-line-says-that-is-a-state-and-not-a-cut-2026-12-25)
  - [D427 — v0.1.0's source count corrected from 1,922 to 1,921 (2026-12-25)](#d427--v010s-source-count-corrected-from-1922-to-1921-2026-12-25)
  - [D433 — v0.4.0 is dated the day its work was done, not the day it was written up (2026-12-27)](#d433--v040-is-dated-the-day-its-work-was-done-not-the-day-it-was-written-up-2026-12-27)
  - [D445 — v0.5.0 is cut on 27 December 2026, and the next release is v0.6.0 (2026-12-27)](#d445--v050-is-cut-on-27-december-2026-and-the-next-release-is-v060-2026-12-27)
  - [D465 — v0.6.0 is cut on 29 December 2026 (2026-12-29)](#d465--v060-is-cut-on-29-december-2026-2026-12-29)
  - [D424 — A figure's drawing and its description must state the same magnitudes (2026-12-25)](#d424--a-figures-drawing-and-its-description-must-state-the-same-magnitudes-2026-12-25)
  - [D425 — A figure is checked against its own description, not against the row it illustrates (2026-12-25)](#d425--a-figure-is-checked-against-its-own-description-not-against-the-row-it-illustrates-2026-12-25)
  - [D426 — Three figure descriptions amended so the number check runs with no allowlist (2026-12-25)](#d426--three-figure-descriptions-amended-so-the-number-check-runs-with-no-allowlist-2026-12-25)
  - [D456 — CI runs the data check, a full build and the suite on every push and pull request, with made-up rank and price fixtures (2026-12-28)](#d456--ci-runs-the-data-check-a-full-build-and-the-suite-on-every-push-and-pull-request-with-made-up-rank-and-price-fixtures-2026-12-28)
  - [D458 — build.py --stale lists what has not been checked for 14 days, by hand only (2026-12-28)](#d458--buildpy---stale-lists-what-has-not-been-checked-for-14-days-by-hand-only-2026-12-28)
  - [D459 — The data is downloadable as JSON and CSV, with a Data page, and the changelog has an Atom feed (2026-12-28)](#d459--the-data-is-downloadable-as-json-and-csv-with-a-data-page-and-the-changelog-has-an-atom-feed-2026-12-28)
- [Workflow and commits](#workflow-and-commits)
  - [D105 — Plan first, stop at each phase (2026-12-09)](#d105--plan-first-stop-at-each-phase-2026-12-09)
  - [D106 — A cryptography review before the tests (2026-12-10)](#d106--a-cryptography-review-before-the-tests-2026-12-10)
  - [D18 — Commits: unsigned by the assistant, signed by the maintainer (2026-12-10)](#d18--commits-unsigned-by-the-assistant-signed-by-the-maintainer-2026-12-10)
  - [D25 — Commit signing off for the whole repository (2026-12-11)](#d25--commit-signing-off-for-the-whole-repository-2026-12-11)
  - [D26 — Test edits: counts and fixtures need no question (2026-12-11)](#d26--test-edits-counts-and-fixtures-need-no-question-2026-12-11)
  - [D107 — Ship version 2 before version 3 (2026-12-11)](#d107--ship-version-2-before-version-3-2026-12-11)
  - [D142 — Triage before building, two expert reviews after (2026-12-14)](#d142--triage-before-building-two-expert-reviews-after-2026-12-14)
  - [D143 — Commits and test edits in this run (2026-12-14)](#d143--commits-and-test-edits-in-this-run-2026-12-14)
  - [D161 — Later phases run on fresh seats (2026-12-14)](#d161--later-phases-run-on-fresh-seats-2026-12-14)
  - [D169 — Plan #71 run: ownership, small fixes and test phase (2026-12-15)](#d169--plan-71-run-ownership-small-fixes-and-test-phase-2026-12-15)
  - [D182 — Plan #72 run: phases, fresh seats and one rebuild (2026-12-15)](#d182--plan-72-run-phases-fresh-seats-and-one-rebuild-2026-12-15)
  - [D183 — Validator findings for plan #72, partly applied (2026-12-15)](#d183--validator-findings-for-plan-72-partly-applied-2026-12-15)
  - [D184 — The decision log's contents list is regenerated after each entry (2026-12-15)](#d184--the-decision-logs-contents-list-is-regenerated-after-each-entry-2026-12-15)
  - [D213 — The AI-language check over the published prose, partly applied (2026-12-17)](#d213--the-ai-language-check-over-the-published-prose-partly-applied-2026-12-17)
  - [D214 — Crossmint's Stellar signers are Live, and three smart-wallet rows name their scheme (2026-12-17)](#d214--crossmints-stellar-signers-are-live-and-three-smart-wallet-rows-name-their-scheme-2026-12-17)
  - [D215 — The wallet news refresh of 17 December 2026, and what a "nothing found" sentence must say (2026-12-17)](#d215--the-wallet-news-refresh-of-17-december-2026-and-what-a-nothing-found-sentence-must-say-2026-12-17)
  - [D216 — Claims left out of the wallet rows, and why (2026-12-17)](#d216--claims-left-out-of-the-wallet-rows-and-why-2026-12-17)
  - [D219 — The channel layer turns on whether a key exchange exists, not on whether the device is air-gapped (2026-12-17)](#d219--the-channel-layer-turns-on-whether-a-key-exchange-exists-not-on-whether-the-device-is-air-gapped-2026-12-17)

<!-- /toc -->

## Scope and audience

### D64 — One view of who migrates what (2026-12-09)

- **Decision:** a public, privacy-respecting static site that tracks the post-quantum roadmap of blockchains and related infrastructure, with every claim traceable to its source and the concepts explained on the same site.
- **Decided by:** the maintainer (initial request, then the restated intent confirmed: "Yes, that's it"). First plan, intent.
- **Why:** since the NSA advisory of 2 December 2026, post-quantum news is spread across blogs, governance forums, GitHub and X. Nobody gave one view of who is migrating what, with which algorithm, by when, and what is still missing.
- **Alternatives considered:** none recorded. The non-goals were set at the same time: no comment section, newsletter, analytics, server-side search, live X embed, price data or investment advice.

### D65 — Categories at launch (2026-12-09)

- **Decision:** Blockchains, Oracles, Cross-chain bridges and Hardware wallets, plus Guidance and regulation and a News timeline. Four categories were researched anew: Stablecoin issuers, Software wallets, Custody / MPC / HSM, and Rollup proof systems.
- **Decided by:** the maintainer. The first four came with the initial request; the four extra ones were chosen from a multi-select list, all four taken. First plan, D3.
- **Why:** the maintainer asked for these four "+ any other category you may found useful".
- **Alternatives considered:** each extra category was offered on its own; all four were chosen.

### D66 — Reader sections: lessons, algorithm pages, gaps (2026-12-09)

- **Decision:** a Learn section of short lessons: the threat, what is exposed on chain, harvest-now-decrypt-later versus forgery, accounts versus consensus, hybrid signatures, bridges and oracles, how to read the site. One page per algorithm, grouped by family. A Gaps page that says per category what is missing, each gap citing its evidence.
- **Decided by:** the maintainer asked for a learning section, a section on the algorithms and a gaps section; the form of each was an assistant default, accepted. First plan, D4, D5 and D8.
- **Why:** a reader without a cryptography background should be able to follow, and the site should say what still has to improve (the maintainer's request).

### D67 — English, written for a public audience (2026-12-09)

- **Decision:** the site is in English. The starting drafts' "takeaways for custodians" became neutral "what holders and integrators should check".
- **Decided by:** assistant default, accepted. First plan, D13.
- **Why:** the site is public, while the drafts it started from were written for an internal audience.

### D68 — Disclaimer on every page (2026-12-09)

- **Decision:** every page states the snapshot date, that the site was prepared with Claude (Anthropic, a company discussed on the site), that it is not investment advice, that primary sources are preferred and media are marked.
- **Decided by:** assistant default, accepted. First plan, D15.
- **Why:** not recorded.
- **Status:** the About page carries the full disclaimer; the footer and the legend carry the rest.

### D69 — An X-account graph, with an Accounts page (2026-12-09)

- **Decision:** a curated graph of X accounts, kept outside this repository, with an export shown on an Accounts page. It links topics, organisations, people and handles, each handle backed by evidence from the organisation's own site.
- **Decided by:** the maintainer asked for a structure that finds the X profiles relevant to a topic and chose where it lives from three options. First plan, D10.
- **Why:** a lot of post-quantum news is published on X, and the maintainer wanted to find who to follow for each topic.
- **Status:** the Accounts page was removed by [D51](#d51--no-accounts-page-2026-12-11). The graph itself is kept outside the repository.

### D1 — Phase 2 built from the maintainer's feedback (2026-12-10)

- **Decision:** the second phase of the site is the maintainer's feedback of 2026-12-10: the requests, the table of 11 contradictions with primary sources, three unsourced claims, and the findings on ranking sources. A request not covered goes to the next plan.
- **Decided by:** the maintainer ("update roadmap and plan the next phase with my feedback"). Plan D1.
- **Why:** the site was live, and the maintainer's reading found errors and missing features.

### D13 — Title "Post-quantum migration tracker" (2026-12-10)

- **Decision:** the site is titled "Post-quantum migration tracker", with the subtitle "Blockchains, wallets, custody and infrastructure: what each project has published" under the title and in each page's description.
- **Decided by:** the maintainer chose the title; the placement of the subtitle was an assistant default, accepted. Plan D13.
- **Why:** the maintainer wanted the site to stay sober and factual, "without marketing", and asked whether the title could be improved.
- **Alternatives considered:** "Post-quantum readiness tracker"; keeping "Post-quantum roadmap".

### D15 — Corrections invited on X (2026-12-10)

- **Decision:** every page's footer and the About page say "Something missing or wrong? Tell me on X", with a plain link to the author's X profile. No form.
- **Decided by:** the maintainer. Plan D15.
- **Why:** the maintainer asked for a note inviting readers to report errors; a form would break the no-form rule of [D96](#d96--privacy-by-construction-2026-12-09).

### D51 — No Accounts page (2026-12-11)

- **Decision:** the Accounts page, its data file and its tests are removed. An X account appears on the site only as the author of a cited reference, each such reference saying "(on X)".
- **Decided by:** the maintainer. Plan D51.
- **Why:** in the maintainer's words, "I would prefer to keep them internal … and only keep account used to reference when their post/blog have been used in the website".
- **Status:** supersedes the Accounts page of [D69](#d69--an-x-account-graph-with-an-accounts-page-2026-12-09).

### D70 — Repository renamed post-quantum-migration (2026-12-11)

- **Decision:** the GitHub repository became `rya-sge/post-quantum-migration`, so the site moved to `rya-sge.github.io/post-quantum-migration/`.
- **Decided by:** the maintainer.
- **Why:** not recorded. The name matches the site's title ([D13](#d13--title-post-quantum-migration-tracker-2026-12-10)).

### D127 — Five Guidance rows: Singapore, China, US federal, international (2026-12-14)

- **Decision:** Guidance gains five rows: `csa` (CSA, Singapore), `mas` (MAS, Singapore), `cn-sca` (China's commercial cryptography authority), `us-federal` (EO 14412 and OMB M-26-15) and `international` (the G7 Cyber Expert Group roadmap and the G7 call to action).
- The ANSSI and NCSC rows keep the G7 call to action as their latest item; the `international` row cites the same references.
- The same run moved OMB M-26-15's sentence off the Timeline event citing TL-0212 (it stays on the TL-0213 event), fixed GU-0017's publisher and day, and added two Timeline events: CSA's advisory AD-2026-020 (citing GU-0045) and NGCC round 1 (citing GU-0051 and GU-0052).
- **Decided by:** the maintainer, from the Guidance review's triage (plan D1, D28, D40).
- **Why:** the second Guidance review found Singapore, China, the US federal orders and the G7 work missing.

### D128 — New bridge families: Bitcoin, committee, IBC and zk-rollup bridges (2026-12-14)

- **Decision:** Cross-chain bridges grows from 13 to 25 rows: tBTC, WBTC and cbBTC; the Avalanche Bridge, Ronin, Hyperliquid and NEAR's Omni Bridge; IBC; the Linea, Scroll, ZKsync and Polygon zkEVM/AggLayer canonical bridges.
- A zk-rollup bridge row covers the bridge contracts and their keys; the proof and its curve stay on Rollup proofs, and the two rows link both ways.
- A committee or IBC row links one way to its network's Blockchains row.
- ZK light-client bridges get a row only for a deployed product with its own public code. Across's SP1-Helios and IBC Eureka are described on their rows, and a page gap explains the design.
- NEAR's row is the Omni Bridge, the bridge in use, not Rainbow.
- **Decided by:** the maintainer, from the Bridges review's triage (plan D5–D8, D35, D49); the link rule is an assistant default the maintainer accepted with the plan.
- **Why:** the Bridges review listed these as the largest omissions.
- **Status:** partly superseded by [D156](#d156--a-wrapped-assets-page-2026-12-14): WBTC and cbBTC moved to Wrapped assets.

### D174 — Terms of use page, licences and the "Glossary" name (2026-12-15)

- **Decision:** a new `terms-of-use.html` page, linked in every footer beside Privacy, gives the licences, a ready citation line, and says there is no warranty and no investment or legal advice.
  - The code is under MIT, in a `LICENSE` file.
  - The text and data are under CC BY 4.0. Quotes and names from cited sources stay their owners'.
  - The citation line names the maintainer's chosen short name and X handle. The page links no repository (D42).
  - The glossary keeps its URL `terms.html` and its anchors, but is called "Glossary" everywhere, including the "Reading this site" lesson.
- **Why:** the maintainer asked for a short terms section saying how to cite the site and its author, and for an MIT licence on the repository.
- **Alternatives considered:** a section on the About page; a new page with the glossary name unchanged; MIT for everything; MIT for the code with the text reserved.
- **Decided by:** the maintainer (licences, page, citation name); the page's five-part content and the list of places renamed were assistant defaults the maintainer accepted. Plan #72 D2–D5, D25.

### D191 — A proposal whose post-quantum part is unspecified is not given a row (2026-12-17)

- **Decision:** a published proposal earns an entry when its post-quantum content is specified, not when it is announced as a later stage. Until then it is recorded where it bears on an existing row, with its status stated exactly.
- **Why:** a bundled Bitcoin soft-fork proposal of December 2026 specifies, in its first stage, a stronger classical curve, and defers its hash-based signatures to an unspecified second stage. Its drafts carry no assigned number and its pull request targets the proposers' own repository rather than Bitcoin's, so a row would have implied a standing the proposal does not yet have. It is relevant nonetheless, because it states that it replaces a proposal the site already covers.
- **Alternatives considered:** a row at level "research", rejected because the first stage is not post-quantum at all and a row would place it on the wrong scale (see [D188](#d188--a-stronger-classical-curve-is-never-shown-as-post-quantum-progress-2026-12-17)).
- **Decided by:** an assistant default applied in plan #73; awaiting the maintainer's confirmation.

### D193 — The Guidance page carries no check date, for now (2026-12-17)

- **Decision:** the Guidance page keeps no `as_of`, so it shows no "checked" date and the sitemap gives it no `<lastmod>`. Stablecoins and Rollup proofs, which are categories, both carry 2026-12-17.
- **Why:** adding one touches both the data and the renderer, and the sitemap rule (D115) would have to say what a non-category page's `<lastmod>` comes from. That is a change of its own, not a line in this plan.
- **Status:** open for plan #74. A test fails the day a check date is added without the rest, so the gap cannot be closed halfway in silence.
- **Decided by:** raised by the seat writing the date tests (plan #73, T20); an assistant default, awaiting the maintainer's confirmation.

### D197 — Two quantum-hardware vendors the plan named are not in the roadmap table, for different reasons (2026-12-17)

- **Decision:** the quantum page's roadmap table carries QuEra's rows and not PsiQuantum's or Rigetti's. The two absences are not the same and are reported separately.
  - **PsiQuantum** is on the page, with two hardware rows; only the roadmap table lacks it, because its own pages state no year. D79 refuses a roadmap row with no published year.
  - **Rigetti** appears nowhere on the site: no row, no hardware result, no reference, checked against a fresh build. Its pages answered 503 and 403 when read, so nothing was ever sourced.
- **Why:** a roadmap row needs a year published by the vendor, and neither vendor supplies one; inventing a year from press coverage is the aggregator behaviour this site refuses (see the primary-source rule).
- **Alternatives considered:** a test asserting that every vendor the plan names is visible somewhere, rejected because it passes for PsiQuantum and fails for Rigetti; and carrying Rigetti as a named exception in a test, rejected because that freezes its absence as if it were intended.
- **Status:** Rigetti stays a re-read for a later plan, since the failure was the site refusing automated reads, not an absence of published material.
- **Decided by:** found by the seat writing the quantum-page tests (plan #73, T18), which wrote no test asserting either absence; an assistant default, awaiting the maintainer's confirmation.

### D202 — What plan #73 shipped (2026-12-17)

- **Decision:** this entry records the features of plan #73, so the log says what the site gained and not only which rules were tightened.
  - **The glossary** gets an A to Z bar in place of the old "All terms" list, a visible one-sentence definition per entry, the long text and the references folded into a "More" element, and a forgiving filter that announces "N of M terms" and files digits and symbols under "#". Without the script the page is complete and the filter box absent.
  - **The Quantum computers page** is restructured under [D201](#d201--the-quantum-page-is-no-longer-tables-only-2026-12-17): two figure-and-table pairs for demonstrated and needed logical qubits, a milestones box, the physical-model column, and cards on a phone.
  - **A Node upgrades page**, one row per post-quantum node or client release or network activation, linked from each chain row and the Blockchains page, in the sitemap and the menu. Its grouping is recorded separately in [D203](#d203--the-node-upgrades-page-groups-by-chain-and-a-scheduled-step-can-lead-it-2026-12-17).
  - **Sharing and indexing:** canonical and preview tags on every page, a "Privacy policy" link, one date format across the site apart from the standards strip ([D192](#d192--the-standards-strip-keeps-short-date-labels-and-this-is-why-2026-12-17)), and a `robots.txt` ([D200](#d200--a-robotstxt-is-shipped-even-though-crawlers-read-it-only-at-a-hosts-root-2026-12-17)).
  - **A rebuilt header:** five section tabs with the categories under them, Learn and About outside the tabs, `aria-current` on the current page and on its tab, a one-line description per category, and a "Menu" control on a phone. The run's previous menu tests were retargeted to it rather than skipped.
  - **The home page** gains "What changed" and "Dates to watch" lists built from the data, and **the Timeline and References pages** fold their years and lists.
  - **Phone cards** on every remaining wide table, and full width on large screens.
- **Why:** the validator's blocker V1-4, on this task's own done-when: the log had gained only the plan's content rules, so a reader of the log would not learn that any of these shipped.
- **Decided by:** the features are the maintainer's, through the plan's interview and the 15 Dec whole-site review; this entry is the record of them, written at O55.

### D203 — The Node upgrades page groups by chain, and a scheduled step can lead it (2026-12-17)

- **Decision:** the page is one table per chain rather than a single table of every release. Rows are newest first inside a chain, and a chain sits where its own newest entry puts it, scheduled entries included. The intro and the menu line both say so.
- **Why:** the plan asked for one table. A table per chain reads better, because a reader arrives asking about one chain and a single table interleaves seventeen of them.
- **What was actually wrong, which is not what the finding said:** the validator reported that the page claims "newest first" while NEAR's July 2026 row sits above Zcash's 17 December one. Read directly, the page's intro already said "newest first, under the chain they belong to", and NEAR leads because its own newest entries are two steps scheduled for February and March 2027, which are the newest on the page; inside every group the rows are newest first. **The sort was correct.** The single overstatement was the menu description, which said "newest first" unqualified; it now says "within each chain".
- **The consequence worth stating, which neither the plan nor the finding raised:** ranking a chain by its newest entry means a chain whose next step is scheduled for next year sits above one that shipped last week. That is the right order for a reader watching what is coming, but "newest first" invites the opposite reading, so the intro now says it plainly.
- **Alternatives considered:** one table of every release, which is what the plan specified and which makes a single chain's history hard to follow; and ranking a chain by its newest *shipped* entry, which would hide the chains with the nearest upcoming work.
- **Status:** departs from the plan's D12 "one table"; the rest of that decision stands.
- **Decided by:** the grouping is an assistant default, awaiting the maintainer's confirmation. The wording fix follows the validator's finding V1-6, whose diagnosis did not hold but which pointed at a real overstatement.

### D222 — A page dated by the build says so, instead of promising dates that are still ahead (2026-12-18)

- **Decision:** the Timeline and the home page no longer claim to list "every date still ahead". Each names the day the page was built and says the dates were ahead on that day, so the sentence stays true after the build day passes.
- **Why:** the claim was false on the published site. On 18 December the Timeline said "Every date still ahead that a source has set: 40 of them" and then listed "Zcash, 17 Dec 2026: the chain passed NU8's Mainnet activation height" — a date behind, under a heading promising dates ahead, contradicting itself inside one list item.
- **The cause is structural, not a typo.** `pqsite/render/timeline.py` selects the list against the build day, GitHub Pages serves a static build, and nothing rebuilds it at midnight. The count fell from 40 to 39 overnight with nobody editing anything, and Canton's 19 December and BNB's 21 December entries expire within days.
- **Alternatives considered:** a scheduled rebuild, which keeps the stronger claim but adds infrastructure and a new silent failure mode when the job stops; and leaving the wording and treating the mismatch as a build-freshness problem, which was rejected because the page would stay wrong between rebuilds however often they ran.
- **What this does not change:** the list is still computed against the build day, and the Node upgrades page keeps "scheduled: a dated activation still ahead", which defines a word rather than promising a list.
- **Decided by:** the maintainer, 18 December 2026, choosing the wording fix over a scheduled rebuild after the contradiction was shown to them. Found by w4 while rebuilding at `c99b31a`, from the artefact w5 reported as `#5242`.

### D236 — "Within 30 days": the imminent few are highlighted, and each says how far off it is (2026-12-18)

- **Decision:** "Dates to watch" on the Timeline opens with a band of cards, "Within 30 days": the blockchain dates whose period ends within 30 days of the build day, soonest first, at most five of them.
- **The rule is the maintainer's**, in their words: "Within 30 days and top 5 blockchains".
- **"Top 5" is read as a cap, not as the five largest chains**, confirmed by the maintainer. The reading is written down because it is not the only one the words allow. On a market-rank reading the band would have been empty on the day it shipped, since Canton Network and TON are not among the largest chains; a cap is the only reading under which the feature shows anything.
- **"Blockchains" is the Blockchains category's rows, and the scheduled node upgrades.** Every Node upgrades row is a chain of that same category, so a scheduled activation is a date about a network that already has a Blockchains row, shown on another page. A rollup proof system, a Bitcoin layer and a standards deadline are not rows of that category, and stay in the list below. This is what keeps ZKsync's Airbender date out of the band while a Node upgrades activation would enter it. **Awaiting the maintainer's confirmation**; it changes nothing today, as both scheduled upgrades are more than 30 days off.
- **Why a band at all.** "19 Dec 2026" and "Q1 2027" render in visually identical rows in the list, so nothing told a reader that the first was the next day. Imminence is the one thing this section exists to convey, and the page left the reader to compute it.
- **What each card adds, and does not repeat.** It carries how far off the date is, which neither the list nor the home page gives. The rest is the list's own material: who set the date, linking its row, and what happens in the source's own words.
- **A period is never dressed up as a day.** A date the source set to the day counts to that day ("In 3 days") and the card names the day. A month, a quarter or a year counts only to the end of the period the source named ("Within 13 days"), and the card says that no day is set and names that end.
- **No card says "today", "tomorrow" or "this month".** [D222](#d222--a-page-dated-by-the-build-says-so-instead-of-promising-dates-that-are-still-ahead-2026-12-18) made the section name the day it counts from, because a static build cannot speak about the reader's own today. A countdown is that same problem one step further, so the words count from the build day the sentence just above the band has named, and a test forbids the stale ones.
- **Fewer than three qualifying dates:** the band shows however many do, and nothing at all when none does. It is never padded with dates that are further off, so the heading cannot promise a window the cards fall outside.
- **Urgency is never carried by a colour.** Every card is drawn identically, the accent rule down its left side saying nothing about any one of them; how soon a date is lives in its words and in its place in the order. [D92](#d92--a-status-is-a-shape-and-a-word-never-colour-alone-2026-12-09) asks for a cue that is not colour, and here there is no colour cue for one to supplement. A test fails if any rule singles out a card by its position or its state.
- **Not on the home page.** The home page already lists the eight soonest dates, so a band there would be a third copy of the same vocabulary.
- **One existing assertion was narrowed, not weakened.** `tests/test_home_lists_73.py` compared the home list with every `<li>` of the Timeline's section, which now includes the band's cards. It reads the year lists instead, and was checked to still fail when either page drops or shifts a date.
- **Alternatives considered:**
  - falling back to the soonest few when under three qualify, which puts dates months away under a heading about the next 30 days;
  - hiding the band below three, which hides the single most urgent date exactly when there is one;
  - "tomorrow" and "this month", which read as claims about the reader's today and stop being true the day after the build;
  - a colour or a weight per urgency level, which would need a second cue and would grade dates the sources do not grade;
  - placing the band directly under the `<h2>`, which would have put a countdown on the page above the sentence naming the day it counts from.
- **Decided by:** the maintainer gave the selection rule on 18 December 2026 and confirmed the reading of "top 5" as a cap. The design, the wording, the precision marker and the fallback are assistant defaults, confirmed by the run's orchestrator. The scope of "blockchains" above is awaiting the maintainer.

### D306 — Germany's BSI gets a Guidance row, built only from BSI's own documents (2026-12-22)

- **Decision:** Guidance gains a `bsi` row (BSI, Germany), placed after `anssi` so the European national authorities read together before the EU row. Every figure in it comes from a BSI document, and the row cites no secondary source at all.
- **Why:** the third Guidance review's first and largest proposal was a BSI row, and it was right that Germany was the page's largest gap. But eleven of its twelve references were third parties, media or vendors. This page's whole subject is what an authority itself says, so a vendor's account of a BSI deadline is the one thing on it that cannot stand in for the authority. [D127](#d127--five-guidance-rows-singapore-china-us-federal-international-2026-12-14) added five rows the same way, from the authorities themselves.
- **bsi.bund.de is reachable, which had been recorded otherwise.** The earlier failure, a 303 to a cookie-consent page, came from a download URL missing its `?__blob=publicationFile` query, not from a bot gate. With the query, TR-02102-1 and the national guideline download on the first try.
- **What BSI's own documents confirmed:** the press release of 3 December 2026, which advises a quick and consistent switch, high-risk use cases as early as possible, and gives no new date; TR-02102-1 version 2026-01, as of 23 January 2026, whose section 2.1 carries end-2031 for classical key agreement used on its own, end-2030 for very high protection requirements and end-2035 for classical signatures; and the joint guideline of BMDS, BMI and BSI, which settles the two dates in circulation as the document's own date, 11 September 2026, and its publication date, 12 October 2026.
- **What they contradicted, and which the row therefore does not say:** the review had hybrid as *required*, where TR-02102-1 says the recommended quantum-safe mechanisms "should be used in 'hybrid' form"; and it proposed printing ML-KEM with FrodoKEM and Classic McEliece options, where BSI now recommends not using Classic McEliece for new developments or when planning new cryptographic applications. That is a recommendation and not a break: the same advisory says "the results to date do not allow for a practical attack" at the parameter sets TR-02102-1 recommends, its register is "should" and "at this time", and the next version of TR-02102 is due early in 2027. The easy overcorrection is to write that the scheme is broken, and it is not.
- **The notice that 256-bit elliptic curves should be replaced by curves of at least 384 bits is real, and is BSI's own text**, but it says more than the report it was taken from, and the row carries all three qualifications: BSI's assessment is that 256-bit *and* 384-bit curves could fall below TR-02102-1's 120-bit target; the key-length rise applies only where a direct move to quantum-safe cryptography is not possible in a timely manner; and it "cannot replace the transition to quantum-safe cryptography and should not delay it".
- **That notice is undated, and the row says so rather than repeating the reported day.** BSI's press feed runs to 16 December 2026 with nothing after it, the page serves no last-modified header, and TR-02102 is absent from BSI's list of Technical Guidelines by change date for December. So 18 December is the report's date, not BSI's, and the row gives the day the page was read ([D259](#d259--a-source-with-no-publication-date-of-its-own-says-undated-2026-12-19)).
- **The deadline cell keeps the authority's own force** ([D129](#d129--guidance-deadlines-say-required-proposed-or-encouraged-2026-12-14)): recommended, with no general statutory deadline for companies. The guideline calls its own dates "dringende Empfehlungen" and asks the IT-Planungsrat and UP KRITIS to adopt them bindingly; the one deadline BSI has itself made binding covers approved classified-information IT security products, by 2030. The review's "most prescriptive European authority" is not supportable and is not on the page.
- **The EU row points at the new row instead of restating its dates** ([D45](#d45--coinbase-in-both-categories-2026-12-11)): it gains one sentence saying that national implementations now exist, Germany first.
- **What this decision does not add:** no row for Canada, Australia, the Netherlands, Japan, South Korea, the EU financial supervisors, or Germany's own financial supervisor BaFin. Each stays an open scope question for the maintainer, and BaFin is the best-evidenced of them.
- **Alternatives considered:** the row as the review proposed it, from its secondary sources, rejected because the page would then attribute to BSI figures that no BSI document had been read for ([D284](#d284--the-bn254-warning-states-a-conclusion-and-no-argument-2026-12-21)); and leaving Germany out until TR-02102-1 is stored locally, rejected once BSI answered directly, since the documents could be read and cited the same day.
- **Decided by:** the maintainer approved adding BSI. The sourcing discipline, the placement and the wording are assistant defaults under the run's brief, which required the row to be built from BSI's own publications or not at all.

### D322 — The cross-category gaps gain the EIP-7932 and EIP-8052 algorithm-type conflict (2026-12-22)

- **Decision:** `data/gaps.json` gains an eighteenth gap: EIP-7932 requires a signature algorithm type below 127 and reserves `0x7F`, while EIP-8052 gives Falcon-512 the types `0xFA` and `0xFB` and claims compliance with EIP-7932 without addressing that limit. It is cited from each proposal's own text, at a pinned commit, and never from the ERC that pointed at it.
- **Why:** a numbering conflict between two Ethereum proposals is unfinished business on the way to post-quantum signatures, which is what the Gaps page is for. It is also checkable from primary text alone, so it does not depend on anyone's summary of it ([D284](#d284--the-bn254-warning-states-a-conclusion-and-no-argument-2026-12-21)).
- **The clause reports the conflict and not its outcome.** Drafts conflict and get reconciled; which side moves is the editors' to decide, and the clause says so. It is also worded so that it cannot be read as a claim that a standard clients implement is broken — neither proposal is final, and neither is implemented on mainnet.
- **It carries the date it was checked and the version it read.** Both pages were read live on 22 December 2026, and neither `eips.ethereum.org` page shows a last-changed date — only "Created", in 2025. So each reference pins the repository commit instead: EIP-7932 at `96d53ec2` (4 June 2026) and EIP-8052 at `87b06609` (18 February 2026). A bare rendered-page URL would have been a citation to a moving target ([D195](#d195--every-github-reference-names-a-commit-whatever-its-kind-2026-12-17), [D259](#d259--a-source-with-no-publication-date-of-its-own-says-undated-2026-12-19)).
- **The clause also carries the half that was resolved, in one sentence**, because it is the more useful fact: EIP-8051 moved ML-DSA-65 and ML-DSA-87 to `0x12` and `0x13` on 10 December 2026 (`bdec619a`), below the limit and taken from each scheme's NIST object identifier, and no longer defines ML-DSA-44. A clause reporting only an unresolved conflict would hide the process working.
- **Why it is not cited to ERC-8543, which is where it was found.** That draft's algorithm-type table still blames EIP-8051 for `0xD1` and ML-DSA-44. It was accurate when the ERC was created on 5 December 2026 and went stale five days later, and its own update of 17 December did not catch it. Citing it would have imported a stale claim behind a current-looking citation — the same trap found the same day in ERC-8373's leanSPHINCS profile ([D323](#d323--no-leansphincs-figure-is-taken-from-erc-8373s-profile-extension-2026-12-22)).
- **The conflict is not fresh churn, which is part of why it is worth publishing.** EIP-8052 has not changed since 18 February 2026 and EIP-7932 not since 4 June 2026, so the disagreement has stood for months rather than being a drafting state of the week.
- **`data/standards.json` gains EIP-7932 and EIP-8052**, taking it from 69 entries to 71, because the site names a standard through a `[[std:id]]` marker and a marker only resolves for a registered id ([D7](#d7--standards-become-links-never-a-citation-2026-12-10)). EIP-8051 was registered already. Naming any of the three in bare prose fails `tests/test_data_v2.py::StandardMarkerTest`, which `build.py --check` does not catch — the first draft of this clause did exactly that.
- **What this decision does not add:** EIP-8052's internal disagreement about its own signature size — `MAX_SIZE = 667` in the text against `len(signature_info) == 699` in its `verify` pseudocode — and its precompile addresses being "TBD by ACD". One clause carries one claim. The size inconsistency is a one-party drafting error, which tells a reader nothing about the migration, where a conflict needing two parties to settle does; it is also the kind of thing fixed without announcement, so a dated clause about it would go stale quickly.
- **Alternatives considered:** leaving it out, on the ground that an unsettled number between two drafts is normal drafting, rejected because the Gaps page exists for exactly that kind of unfinished business; waiting for the editors, rejected because the clause is dated and makes no prediction; and adding a scheduled re-check, which the maintainer declined.
- **Decided by:** the maintainer, on a seat's recommendation, after the conflict was found while reading six post-quantum ERC pull requests. The scope of the clause — the surviving half only, no ML-DSA-44, no ERC-8543 — is the orchestrator's, confirmed before it was written.

### D324 — EIP-8425 gets one sentence on the Ethereum row, because the row already poses the question it answers (2026-12-22)

- **Decision:** the Ethereum row's J\* paragraph gains one sentence naming EIP-8425, *secp256k1 Retirement and Account Recovery*: it would have clients reject protocol-validated secp256k1 signatures, remove `ecRecover`, and let an owner who missed migration recover the same address by a hash-based zero-knowledge proof of the wallet seed. The sentence says no fork has adopted it. `data/standards.json` gains `eip-8425`, 71 entries to 72.
- **Why:** the paragraph already says in the site's own words that "how existing accounts retire their ECDSA key is still open, with SETSELFDELEGATE (EIP-7851) as the current candidate", and the site already tracks EIP-7851. EIP-8425 is a specification of that retirement, and on 11 December 2026 it was rewritten to build on EIP-7851 directly (`90057c79`). The site carried the mechanism and the open question but not the draft that joins them, and a reader standing on that sentence is the reader who would look for it.
- **Why this clears [D61](#d61--research-level-2026-12-12) where six post-quantum ERCs read the same day did not, stated plainly so the next person does not read it as admitting every draft.** D61 excludes outside work the project has not taken up, and this draft has not been taken up either — which is why it gets a sentence and **no level, no cell and no row**. The narrow ground is that the site itself poses this question, names a candidate for it, and tracks that candidate; the sentence completes a statement the site already makes rather than importing a subject. The six ERCs were proposals about subjects the site covers generally, which is a different and much larger class.
- **The test that keeps this narrow:** a draft earns a sentence only where the page already names the open question and the mechanism it builds on. A draft that merely concerns a topic the site covers does not, which is why ERC-8543, ERC-8547, ERC-8569 and the unnumbered stealth-account proposal got nothing.
- **The existing sentence stays true and was not touched.** The retirement path is still open: EIP-8425 is a Draft, its own text says that whether to activate the response and when "remains a separate decision", and unlike EIP-7851 no fork has scheduled it. The addition is coverage, not a correction.
- **Nothing rests on ERC-8543's account of EIP-8425.** That ERC's motivation turns on a "27 November 2026 revision" removing pre-freeze recovery commitments, and that date could not be confirmed: the file's commits are 29 November, 7 December and 11 December 2026, with none in that window. The sentence cites EIP-8425 itself at a commit and leaves the pre-freeze-commitment history out.
- **Alternatives considered:** a cross-category gaps clause, rejected because the question is Ethereum's and the Gaps page would restate what the row already says; and leaving it out under D61, rejected because the row's own "still open" sentence is what makes the omission visible.
- **Decided by:** the maintainer, on a seat's recommendation, after the draft was found while reading six post-quantum ERC pull requests. The placement and the D61 reasoning are the seat's, confirmed by the run's orchestrator.

### D326 — A changelog page in the About menu, rendered from the file itself (2026-12-22)

- **Decision:** the site gains `changelog.html`, listed in the About menu between About and Terms of use, built by `pqsite/render/changelog.py` from `CHANGELOG.md` itself.
- **Why it renders the file and not a data file of its own:** two copies of a list that several seats append to every day would disagree within a day. The file is the source; the page is a view of it.
- **What the page shows:** the part of the file from `## Unreleased` down. The conventions above that — what earns an entry, the versioning rule, the change types — are written for whoever maintains the file, and the page states in its own words what a reader needs to read an entry.
- **Only a fixed slice of Markdown is accepted:** a release heading, a change-type heading, one-line paragraphs, and bullets one level deep. Anything else is an error naming the line, and a link inside an entry is refused, so no half-rendered `[text](url)` can reach a page.
- **The guard is the test suite, not `--check`.** `CHANGELOG.md` is not a data file, so `build.py --check` never reads it: a malformed line fails the build itself. `tests/test_changelog.py` parses the repository's own file, which is what catches it first.
- **"Unreleased" is shown as "Since the last version"**, with a line saying those changes are already on the site. The same change that edits a row rebuilds the pages, so there is no such thing as an unreleased site change, and calling it unreleased would be false.
- **`<lastmod>`:** the date of the newest numbered release, as the Node upgrades and exposed-keys pages take theirs from their own data ([D115](#d115--a-sitemap-for-search-engines-written-by-the-build-2026-12-13)). Entries not yet in a version carry no date of their own, so they cannot move it.
- **Where it sits:** beside About, because it is about the site itself, and ahead of Terms of use and Privacy policy, which the footer also links and which a reader looks for as a pair at the end of the list. The footer is unchanged.
- **Alternatives considered:** a page built from a `data/changelog.json`, rejected because the file is what a contributor edits; a link to the repository's own file, rejected because [D42](#d42--the-footer-links-the-authors-github-profile-2026-12-11) keeps the repository out of the pages; showing only the data entries and hiding the `Build` and `Documentation` ones, rejected because the type order already puts the data first, and hiding content on a site whose premise is to check the source is the wrong instinct.
- **Decided by:** an assistant default, accepted in advance by the maintainer's request for "a changelog page in About menu".

### D357 — What the Oracles category covers, now that one of its rows signs nothing (2026-12-23)

**Decision:** the Oracles category covers projects that bring a fact from off the chain onto it, however the fact is authorised. The opening paragraph no longer says that an oracle *is* a signer network; it says that most of the rows graded here are one, and a second paragraph names the two that are not.

**UMA is one of them.** It checks no signature on its data: an answer stands because it is bonded, and a disputed one is settled by a token-holder vote. Its row therefore grades no oracle signature of UMA's own, and says so — what a forger would need is the Ethereum account keys of enough voters during a dispute, or of a proposer.

**Flare's FTSO is the other.** It is enshrined in a chain rather than sold as a service, which is why its row and Flare's row on Blockchains grade different keys ([D358](#d358--flare-ftso-gets-a-row-of-its-own-because-it-grades-different-keys-from-flares-chain-row-2026-12-23)).

**The exclusion of LayerZero and Wormhole still holds, on its other limb.** That paragraph used to rest partly on "neither sources facts from off the chain and signs them", and UMA does not sign either, so the sentence would have read as contradicting the new row. It now rests on the two reasons that are true of all eleven rows: each of those two relays state that is already on another chain, and the quorums that attest it are graded on Bridges.

**Why not leave UMA out instead:** a reader looking up an oracle they use is better served by a row that says plainly where the exposure sits than by silence, and "this category does not grade bonds and votes" would be a statement about the page rather than about UMA.

**Alternatives considered:** leaving the introduction unchanged, rejected because two of eleven rows would then contradict the page's own first sentence; excluding UMA under the messaging-layer paragraph, rejected because UMA does source facts from off the chain, which is the thing that paragraph excludes.

**Decided by:** a seat applying the oracles post-quantum review, as an assistant default. The scope of the six rows was the maintainer's; the wording that makes them coherent with the introduction is the seat's and is open to being overruled.

### D381 — A chain with more material than a row can hold gets a page of its own, and one page shape serves every such chain (2026-12-24)

**Decision:** the site gains a dedicated page per chain listed in `sitedata.CHAIN_PAGES`, starting with Bitcoin at `chains/bitcoin.html`. The Blockchains row keeps its summary and its levels and gains one link; the page carries the depth.

Nine more pages are to follow in the same release: Ethereum, Algorand, Aptos, Canton, and the four chains that shipped post-quantum signatures rather than planning them — Abelian, QRL, Zcash and Nervos. Bitcoin was built first to prove the shape before the rest are written on it.

**One template, different content.** The maintainer chose explicitly that a chain which has shipped and a chain which is migrating use the same renderer and the same page shape, with sections filled from whatever that chain's row holds. `sitedata.chain_page_sections` therefore decides from the row which sections a page draws, and a section whose data the chain has not got is absent — heading and lead included — rather than rendered empty.

So Bitcoin, whose accounts are `planned`, has no "Ready for users" section, and Abelian, which has run post-quantum signatures since its genesis, will have no upgrade-path section. Neither page shows an empty slot where the other page has content.

**The sections, in page order:** where the chain stands (its graded cells in full, with its parameters and next milestone), ready for users, the design in one diagram, what has been published, the signature schemes and whether they are standardised, the published upgrade path, what becomes of the classical keys, keys already readable on the chain, the documents the page names, and the chain elsewhere on the site.

**"The signature schemes, and whether they are standardised" is worded for both kinds of chain, and deliberately.** A level says how far a chain has carried its migration and says nothing about whether the scheme behind it has been standardised. That gap is the strongest argument for these pages: a row can read `production` on a scheme nobody has standardised. The section shows each scheme's own `standard` and `status` fields from `algorithms.json` before anything else about it, so the answer is in front of a reader who came for the badge.

**The section lists the published security research for the post-quantum schemes only.** For a scheme nobody has standardised, what is known about its security is the question the reader arrived with, and no standards body's review stands in for it. For the classical schemes the research answers a question the whole site already presumes the answer to, and on Bitcoin's page the two qubit-estimate papers would have been the longest thing on it; the scheme's own page carries them, and the section links there.

**Alternatives considered:**

- a section list shaped around a migrating chain, rejected because it reads as a list of empty slots on a chain that has shipped, which is what the maintainer's "same template, different content" ruling forbids;
- a dedicated standards-conformance section on every page, considered by the maintainer and rejected in favour of the plainer option above;
- a page per chain under `data/` rather than in code, rejected in [D382](#d382--a-dedicated-chain-page-derives-every-figure-and-may-state-none-2026-12-24);
- one renderer per chain, rejected because ten modules would hold one page shape in ten places.

**Decided by:** the maintainer asked for the pages, chose the nine chains and ruled that one template serves them all. The section set, their order and the wording of the schemes heading are a seat's, built on that ruling.

### D390 — The four migrating chains' pages carry no diagram for now (2026-12-25)

**Decision:** the Ethereum, Algorand, Aptos and Canton pages draw no "The design, in one diagram" section. No diagram is placed at their `intro` slot in `data/diagrams.json`, so [`chain_page_sections`](#d381--a-chain-with-more-material-than-a-row-can-hold-gets-a-page-of-its-own-and-one-page-shape-serves-every-such-chain-2026-12-24) omits the section, and none was drawn with the pages.

**Why.** A diagram on a chain page is a claim about that chain's design, drawn from the row's sources, and four of them are a piece of work with their own sourcing rather than a detail of writing the pages. Nothing a reader needs is lost: the graded cells, the published record, the steps and the schemes all render in full, and Bitcoin's page keeps its diagram because one already existed.

**Nothing has to change when a diagram is drawn later.** Placing one at a page's `intro` slot makes the section appear by itself; the only edit then is the lead that section requires, which the prose file is checked for.

**Alternatives considered:**

- one generic migration diagram reused on all four, rejected because a diagram true of every chain says nothing about one;
- holding the four pages back until their diagrams exist, rejected because the sections that carry each chain's own record are ready now and the row already links the page.

**Decided by:** the seat that wrote the four pages, as a default for the maintainer to accept or refuse.

### D392 — Abelian, QRL, Zcash and Nervos get their pages, and the row decides each one's sections (2026-12-25)

**Decision:** the four chains [D381](#d381--a-chain-with-more-material-than-a-row-can-hold-gets-a-page-of-its-own-and-one-page-shape-serves-every-such-chain-2026-12-24) names beside Bitcoin now have pages of their own, at `chains/abelian.html`, `chains/qrl.html`, `chains/zcash.html` and `chains/nervos.html`, with their prose in `data/chain-pages/<id>.json`. No row was edited: the link in a row's details is rendered from `CHAIN_PAGES`, so adding the page adds the link.

**The sections each page draws, and why.** `chain_page_sections` reads the row, so the answer is the row's and not the author's:

- **Abelian and QRL:** where the chain stands, ready for users, what has been published, the signature schemes, what becomes of the classical keys, the chain elsewhere.
- **Zcash:** the same without "Ready for users", because its row carries no `ready` block.
- **Nervos:** the same as Abelian's, plus "The documents this page names", because its row is the only one of the four whose text names a standard.

**None of the four draws the upgrade-path section, and that is a finding worth recording.** It would be natural to say that the two chains post-quantum since their genesis have no path to publish while the two migrating ones do. The data says otherwise: no row of the four holds a `path` field, so Zcash and Nervos draw no such section either. A page may not state a path the row does not hold ([D382](#d382--a-dedicated-chain-page-derives-every-figure-and-may-state-none-2026-12-24)), and giving a row a `path` changes what the Blockchains page claims, which belongs to whoever re-searches that row.

**All four draw "What becomes of the classical keys", the two native chains included.** A chain that never had a classical account key answers the question by not having one, and its row records that answer under the unranked label "No classical key". The section is drawn from `legacy_keys.text`, which all four carry.

**No diagram, for the reason [D390](#d390--the-four-migrating-chains-pages-carry-no-diagram-for-now-2026-12-25) gives for the other four.** Nothing is placed at these pages' `intro` slot, so the design section is absent and appears by itself if a diagram is ever drawn. This paragraph is superseded by [D404](#d404--every-chain-page-draws-a-diagram-and-each-one-is-that-chains-own-2026-12-25): all four now draw one.

**Alternatives considered:**

- adding a `path` to the Zcash and Nervos rows so their pages could show one, rejected above: it is a change to the row's claims, not to this page;
- leaving the "classical keys" section off Abelian and QRL on the grounds that they have none, rejected because "there was never one" is an answer to that question and the row already gives it;
- one lead reused across the four pages, rejected because a lead that fits every chain tells a reader nothing about the one they opened.

**Decided by:** the seat that wrote the four pages, as a default for the maintainer to accept or refuse. The choice of the four chains is the maintainer's, in D381.

**Status:** its no-diagram paragraph is superseded by [D404](#d404--every-chain-page-draws-a-diagram-and-each-one-is-that-chains-own-2026-12-25).

### D404 — Every chain page draws a diagram, and each one is that chain's own (2026-12-25)

**Decision:** all nine dedicated chain pages now draw "The design, in one diagram". Seven diagrams were written for the seven chains that had none, and Ethereum's page takes a diagram that already existed. Each page's prose file gains the `design` lead the section requires, and the third paragraph of each lead names the section in its list.

**Why: a diagram that is true of one chain is the thing a deep page can carry and a table cannot.** [D390](#d390--the-four-migrating-chains-pages-carry-no-diagram-for-now-2026-12-25) left the section off because four diagrams were a piece of work with their own sourcing, and that work is what this change is. Each diagram restates only what the chain's row or the references it cites already say, so a diagram is as correctable as the row behind it.

**What each one draws, in one line.** Algorand: the rekey to a Falcon-1024 account, and the rekey-back and close-out that return authority to the Ed25519 key. Aptos: the authentication key rotating while the address does not. Canton: which keys move to ML-DSA-65 and which parts do not. Zcash: which pool NU8's post-quantum addresses reach. Nervos: the opt-in SPHINCS+ lock script and the classical multisig that can replace or freeze it. Abelian: what authorises a spend at each address type, beside the Blanc Fork's roadmap entry. QRL: the XMSS mainnet and the ML-DSA-87 testnet side by side.

**A title claims no more than the diagram draws**, the rule the Bitcoin diagram was renamed under. "Nervos: an opt-in SPHINCS+ lock script, behind a classical 3-of-5 gate" names the two things in the picture; it does not say Nervos is migrating.

**The counts in `tests/test_diagrams.py` move with the data**, from twelve diagrams to nineteen and from fourteen SVG files to twenty-one. Nothing else in the tests changed.

**Alternatives considered:**

- drawing nothing for QRL, whose row is the thinnest of the seven, rejected because the row holds two networks with different consensus and different signature schemes, and a reader who sees `production` on accounts and `not applicable` on consensus is owed the picture that explains both;
- putting the chains' upgrade paths in the diagrams, rejected because a page may not state a path its row does not hold ([D382](#d382--a-dedicated-chain-page-derives-every-figure-and-may-state-none-2026-12-24)), and five of the eight rows hold none;
- one diagram per chain family (native, migrating), rejected for the reason D390 gave for a generic one.

**Decided by:** a seat, as a default for the maintainer to accept or refuse. The maintainer asked for more diagrams on the chain pages, naming Ethereum and asking for the same across the others.

**Status:** supersedes the no-diagram paragraph of [D390](#d390--the-four-migrating-chains-pages-carry-no-diagram-for-now-2026-12-25) and of [D392](#d392--abelian-qrl-zcash-and-nervos-get-their-pages-and-the-row-decides-each-ones-sections-2026-12-25).

### D405 — Ethereum's page takes the registration diagram, not the aggregation one (2026-12-25)

**Decision:** of the two Ethereum diagrams the site already had, `ethereum-validator-key-registration` is placed at `chains/ethereum.html`. `ethereum-xmss-stark-aggregation` stays where it was, on the Blockchains page beside the row, and is placed nowhere else.

**Why: one of the two draws a design the project has since demoted.** The aggregation diagram draws EIP-8530's leanXMSS-with-STARK-proofs aggregation, and on 22 December 2026 All Core Devs Consensus #194 made PQ Orbit (EIP-8558), which removes the dependency on proof aggregation, the lead change for Izar. Drawing the demoted design under the heading "The design, in one diagram" would say the opposite of what the row says four sections below it.

**The registration diagram also fits the page better.** It covers a step scheduled for Hegotá and the switch at the fork, including what becomes of a validator that did not register, which is the same question the page's "What becomes of the classical keys" section answers for accounts.

**A chain page has one diagram slot, so there is no second place to put the other one.** `_design` reads the `intro` slot alone, so placing both would stack them in one section rather than give each its own.

**A finding this raised, not settled here:** the aggregation diagram's own caption and description do not mention PQ Orbit, so on the Blockchains page it depends on the row's text beside it for that context. Whether to revise it is a question about an existing figure, and is left to the maintainer.

**Alternatives considered:**

- placing both, rejected above;
- placing the aggregation diagram alone, rejected because it draws one mechanism of a superseded design;
- drawing a new Ethereum diagram of the migration as a whole, rejected for now because the row's two layers are carried by different proposals on different schedules, and one picture of both would either leave out the registration detail or repeat it.

**Decided by:** a seat, as a default for the maintainer to accept or refuse.

### D447 — NaoX and an app on X Layer are left out of Blockchains for now (2026-12-28)

**Decision:** NaoX (formerly Naoris Protocol), which presents itself as a post-quantum layer 1, gets no Blockchains row for now. EquityQ, a launchpad app on X Layer, gets no row either.

**Why NaoX waits:**

- Its network is an invite-only pre-mainnet, and no public code, public RPC endpoint or public explorer was found (searched 28 December 2026).
- The only sources are its own site and X account, and they disagree. The X account presents a hash-based backup key for every validator as current, while its site lists SLH-DSA backup keys as planned research.
- Its site also says accounts sign hybrid ECDSA and ML-DSA-87 transactions, and beacon finality still uses classical BLS12-381. Without code, whether the post-quantum signature is mandatory cannot be checked.

**When to revisit:** when a public network, a public RPC endpoint or public code exists.

**Why EquityQ is left out:** it is an application built on X Layer's verification precompile, not a chain, wallet or custody product, and its only source is its own X post. X Layer's own row already records the precompile.

**Alternatives considered:** a NaoX row graded from its site alone, at Testing as a pilot. Refused while the site and the account contradict each other and nothing public can be run or read.

**Decided by:** the maintainer, on 28 December 2026, choosing the recommended option.

### D457 — A GitHub issue form for corrections, linked from the About page alone: a narrow exception to D42 (2026-12-28)

- **Decision:** `.github/ISSUE_TEMPLATE/correction.yml` is a correction form that asks for the category and row, the claim, and a primary source URL with its date. The About page's corrections paragraph links it right after the X note, and X stays a channel. The site shows no email address and stores nothing.
- **The exception to [D42](#d42--the-footer-links-the-authors-github-profile-2026-12-11):** D42 keeps the repository off the site. The form is a place to send a correction, not a link to the project's code, so it is the one repository URL allowed, on About only. `contact_note` and every footer are unchanged and keep the author's profile.
- **Tests:** `tests/test_ready_terms_72.py` and `tests/test_render.py` still refuse any repository link on every page, except that one form URL on About; a new test checks the form link is on About and on no other page. `tests/test_ci_and_corrections.py` keeps the form's category list in step with the site's categories.
- **Decided by:** the maintainer, approving plan pq-improvement-report (D7, D35). Issues must be enabled on the repository for the link to work; the maintainer checks it at the push.
- **Why:** a public form asks every correction for a primary source and leaves a visible trail, without publishing an email address or storing anything on the site. (The maintainer, 2026-12-29, in interview.)
- **Alternatives considered:** X only, or a contact email, as the channel; a link in the footer and on About, superseding D42, or no link on the pages.

## Levels and criteria


### D334 — Blockchains gets a TLS transport column, written only where a chain has published something (2026-12-23)

**Decision:** the Blockchains page gains a third layer, TLS transport, the same layer the six provider pages
already carry. Its cell is written only where a chain has published something about a post-quantum key
exchange on its own connections. Every other row leaves it empty, and an empty cell reads "not recorded".

**Why:** real shipped post-quantum cryptography is accumulating at the transport layer while accounts and
consensus are still planned, and the site had nowhere to put it. Three chains had a shipped hybrid key
exchange that no column on the page could hold.

**This is not a new layer and not a new legend.** `transport` has existed since
[D163](#d163--provider-pages-keys-chain-support-and-tls-transport-2026-12-15), labelled "TLS transport",
shown in the table and never counted in a row's summary. The nine levels carry over unchanged, as was
settled for the CDN and edge page: the site's nine levels, not a legend of its own.

**The level grades the connection, never the keys.** A hybrid key exchange protects the recorded traffic of
the link the cell names. It protects no signature, no account and no consensus vote, and it is no defence
against the forgery every other layer on this site tracks. Every cell says which link it covers, as D163
requires.

**Hybrid is not what makes a cell partly live.** The legend's "one part still classical" reads like a
description of a hybrid key exchange, and it is not meant that way: every post-quantum key exchange
deployed anywhere today is classical plus post-quantum by construction, and D163 has given hybrid transport
full marks on six pages since 15 December. Reading that clause as "hybrid" would drag down every transport
cell on the site. `Partly live` here means the project itself says the deployment is limited — some
endpoints, some subnets, or opt-in.

**Two rules make this column safe, and they are a pair.** A later seat that keeps one without the other
breaks it.

- **A published proposal earns `planned`**, even unmerged, so that a project's own document is recorded
  rather than discarded. BNB Chain's BEP-708 is the case: it concerns the peer-to-peer transport, so there
  is nowhere else in that row for it to live.
- **`None`, `not covered` and `n/a` are never written in this column.** Ninety rows of "no published plan
  found" would be ninety absence claims that nobody searched for and that would have to be re-searched to
  stay true; nine false absence claims had already been corrected on this page this month. An unresearched
  row is therefore an empty cell, which claims nothing, and the validation rejects an absence level in such
  a column as an error rather than a warning.

**How the column is declared:** a category may list a layer in `optional_layers`, meaning its cell is
written where a project has published something and a row without it is not a gap. Without that
declaration the build warns once per row with no cell: adding this layer bare produced 90 such warnings,
measured rather than estimated, which is a to-do list nobody would ever clear and a baseline every other
contributor checks against.

**A column and not a line in the details.** The closest precedent points the other way — the "Old keys"
answer is a detail line and not a ninth column — but its reason was that 63 of 90 rows would carry the same
cell, which is sameness and not sparsity. A transport cell differs in every row, it carries a level, and
the column is the only place three facts can sit side by side in one grammar: a row can now read accounts
`none`, consensus `none`, TLS transport `live`, which is exactly what the Internet Computer's row has to
say and what a paragraph in the details would bury.

**Where the protection is someone else's,** a TLS stack's default or a hosted endpoint rather than the
project's own code, the row carries the level and the cell names whose it is. That is
[D296](#d296--a-product-gets-the-level-for-protection-its-users-actually-get-and-the-cell-says-whose-it-is-2026-12-22),
which says in terms that it reaches beyond the two pages it came from.

**No published figure changes.** The Gaps page's count of chains whose accounts run ahead of their
consensus reads the accounts and consensus levels only, so it keeps both its value and its meaning. The
home page counts blockchains per layer, accounts and consensus named explicitly, and already says a TLS
transport layer is not counted. The page's own intro, menu line and legend note said two layers and are
rewritten, and none of them implies the column is complete.

**The Gaps page gains a nineteenth gap,** because the column needs one sentence that stops a reader taking
three `live` cells for progress towards what the site is about: shipped transport defends recorded traffic
against harvest-now-decrypt-later, which is real and already accruing damage, and does nothing against a
forged signature. The gap says that the column is sparse, and takes its two numbers from the data rather
than from typed digits, so it survives the column growing.

**Applied to four rows:**

- **Filecoin, `live`.** Its plan of 11 December 2026 says Lotus's QUIC and TLS connections already use a
  hybrid post-quantum key exchange, and its technical table says Lotus and Forest. The row carries that
  split rather than the table's wording alone, and says that the hybrid Noise handshake is still going
  through the libp2p specification process and so is not shipped.
- **Fraxtal, `live`.** Frax's article of 7 December 2026 says every public Frax endpoint, the Fraxtal RPC
  included, negotiates X25519MLKEM768. The cell says this is the public RPC edge and not the chain's own
  peer-to-peer links, per D296.
- **Internet Computer, `live`.** A merged dependency change of 17 December 2026 puts X25519MLKEM768 first
  in the default provider that node-to-node TLS starts from. No replica release and no subnet activation is
  cited, and the cell says so. **Its accounts and consensus cells are untouched and stay at `none` with
  their search date of 14 December**, under the ruling of 23 December on a founder's personal account as a
  roadmap source.
- **BNB Chain, `planned`.** BEP-708, a draft specification created on 14 August 2026 for an RLPx handshake
  version 5 that adds X25519 with ML-KEM-768 to the peer-to-peer transport, still open and unmerged. The
  cell says unmerged in its own text and not only in its reference.

**An earlier, dedicated pull request for the Internet Computer change was closed unmerged**, and was nearly
cited here as the evidence that shipped. Only the merged one is cited, and the row names the closed one so
that the next reader does not reach for it. This is the second time this month that a transport-layer claim
about this chain was reported more strongly than its sources support.

**Alternatives considered:** a cell on every row, rejected for the absence claims it would manufacture; a
line in the row's details, rejected above; a layer id of its own, rejected because a reader comparing a
chain with a custodian would meet two labels for one key exchange.

**Decided by:** the maintainer, who ruled that the transport layer gets its own level where a chain has
shipped it, and then ruled on the two points that extended those words: that a published proposal earns
`planned`, and that the gap goes in. The shape of the column, the optional declaration and the ban on
absence levels are a seat's defaults, accepted before they were applied.

### D296 — A product gets the level for protection its users actually get, and the cell says whose it is (2026-12-22)

**Decision:** where a product's transport security comes from its host or its runtime rather than from
its own code, the row carries the level, and the cell names whose link or library provides it. `na`
stays for a component that has no such link at all — a secure element on an I²C bus, a CPU feature, an
architecture specification.

**Why:** two pages were answering the same question opposite ways. On Software key management, step-ca is
`live` and EJBCA `planned` for a post-quantum key exchange their runtimes provide — Go's group and the
JDK's — which neither vendor wrote. On Secure enclaves, AWS Nitro's transport was `na` because an
enclave reaches AWS KMS through the parent instance, so the page credited the endpoint instead of the
enclave.

The enclaves page was already inconsistent with itself, which settled it: Google Confidential Space
carries `production` for post-quantum key exchange on Google's own API endpoints — the inherited case,
already credited — while Nitro, in the same position on the same page, carried `na`.

What this site answers is what a deployer gets, so the level follows the protection and the cell carries
the attribution. The attribution is the condition, not a courtesy: a cell that claimed the protection
without naming whose it was would overstate what the vendor had done.

**Applied:** `enclaves/aws-nitro-enclaves` transport moves `na` → `production`, naming the parent
instance's networking and AWS's documented hybrid post-quantum TLS for all API calls to AWS KMS, and
saying that nothing post-quantum is documented for the enclave's own attestation path. The eleven other
`na` transport cells on that page stand: each is a component with no network of its own.

**Alternatives considered:** never crediting a runtime, which is cleaner attribution but would make the
site understate what a user of step-ca gets today; keeping both patterns scoped by layer, which is the
status quo and leaves a reader to infer which rule a given row followed.

**Status:** reaches beyond the two pages it came from. Raised by the software-KMS seat, which found the
disagreement while settling EJBCA's level; decided by the maintainer.

### D71 — The first level scale, and a dated "none" (2026-12-09)

- **Decision:** each status is one of live, partial, planned, none, not covered or n/a. A "none" cell ends with "(searched YYYY-MM-DD)", which the build checks.
- **Decided by:** assistant default, accepted with the first plan (its hard rule and D17).
- **Why:** a search that finds nothing is not a claim that no work exists, so the cell records when the search was made.
- **Status:** the scale was later extended by [D61](#d61--research-level-2026-12-12), [D62](#d62--in-production-versus-live-announced-2026-12-12) and [D80](#d80--partial-split-into-partly-live-and-testing-2026-12-13).

### D52 — Levels can be hard to tell apart (2026-12-11)

- **Decision:** the About page says that a level is assigned from what the cited sources say and can be debated. Provider categories add that a provider may classify itself differently, and invite corrections with a source. Every category legend and the home overview link the note.
- **Decided by:** the maintainer. Plan D52.
- **Why:** the maintainer: the difference between the levels "can be difficult to assess and subject to interpretation", notably "for wallet providers, HSM, and so on who may have different opinions regarding how to classify themselves".

### D56 — How levels are assigned (2026-12-11)

- **Decision:** the About page gets explicit criteria. Live: in production or generally available, per a cited source. Partial: testnet, devnet, pilot, limited mainnet use or part of the layer. Planned: a commitment by the project, its core contributors or its governance naming at least one concrete element (scheme, component, date, or a formal proposal in its own improvement process). None: nothing of that, including intent with no scheme, component or date.
- **Decided by:** the maintainer asked for the criteria; the wording was proposed by the assistant and reviewed. Plan D56.
- **Why:** the maintainer asked to "explain what are the criteria, what is considered as a plan vs none".
- **Status:** amended by [D74](#d74--a-component-must-be-named-more-narrowly-than-the-product-2026-12-11), [D61](#d61--research-level-2026-12-12), [D62](#d62--in-production-versus-live-announced-2026-12-12), [D80](#d80--partial-split-into-partly-live-and-testing-2026-12-13) and [D81](#d81--production-needs-real-use-opt-in-is-enough-2026-12-13).

### D72 — No level changes without the maintainer (2026-12-11)

- **Decision:** when a new rule or a review puts a cell's level in doubt, the cell goes on a confirmation list with its current and proposed level, a short quote and its source. No level changes silently; the maintainer decides.
- **Decided by:** the maintainer, applied from the row audit of plan D56 and repeated for D61, D62 and every later batch.
- **Why:** a level is a judgment that readers and projects may contest ([D52](#d52--levels-can-be-hard-to-tell-apart-2026-12-11)).

### D73 — Row audit under the new criteria (2026-12-11)

- **Decision:** eight "planned" cells that only stated an intention moved to none, each quoting the intention with the search date: OKX, Kraken and Bitget infrastructure; Hyperliquid accounts and consensus; XRP Ledger consensus; Monad consensus; Midnight accounts. Nine borderline cells stayed planned, each saying what is and is not committed. ZKsync Era consensus stayed partial.
- **Decided by:** the maintainer, from the audit list.
- **Why:** under [D56](#d56--how-levels-are-assigned-2026-12-11), intent with no scheme, component or date is none.
- **Status:** three of the nine borderline cells moved to none with [D74](#d74--a-component-must-be-named-more-narrowly-than-the-product-2026-12-11). Monad consensus moved back to planned with [D79](#d79--level-answers-to-the-first-external-review-2026-12-12).

### D74 — A component must be named more narrowly than the product (2026-12-11)

- **Decision:** in the Planned criterion, "component" means a specific component named more narrowly than the product as a whole (for example checkpoint signatures or firmware updates). The Arbitrum bridge, Avalanche consensus and Intel TDX moved from planned to none. In the same review: Apple Secure Enclave became none with a note on CryptoKit, BitBox none, MetaMask's proof of concept kept as a note on a none row, and a NIST algorithm certificate alone no longer counts as live for a chip.
- **Decided by:** the maintainer, from the options of the cryptography review of version 3.
- **Why:** the review found "component" undefined, which let a vague mention count as a plan.
- **Status:** the Apple Secure Enclave part is superseded by [D122](#d122--four-levels-settled-after-the-expert-review-2026-12-13): Apple's cell is live (announced) since CryptoKit offers ML-KEM and ML-DSA keys for the Secure Enclave.

### D58 — Rollup stage beside the post-quantum levels (2026-12-11)

- **Decision:** the levels stay the only post-quantum scale. The rollup-proofs page alone adds a "Rollup stage (ETHBEAT)" column (Stage 0, 1 or 2) with the note "Decentralisation stage, not post-quantum readiness."
- **Decided by:** the maintainer. Plan D58.
- **Why:** the maintainer found the levels clearer but asked whether rollup stages could also be shown. Stages rate whether users can exit if operators misbehave, not post-quantum readiness.
- **Alternatives considered:** levels only; post-quantum stages of the site's own.

### D61 — Research level (2026-12-12)

- **Decision:** a "research" level between planned and none: the project itself built or published a proof of concept, experiment, benchmark, prototype or paper, but nothing users can use and no commitment. Partial was tightened to something users or customers can use. Outside work the project has not taken up stays none; a commitment plus a proof of concept is planned.
- **Decided by:** the maintainer: the level, its position, a re-check of every row, and its timing. Plan D61.
- **Why:** the maintainer found KuCoin's "partial" overstated: its blog post described "a test with TLS rather than support of a post-quantum blockchain".
- **Alternatives considered:** placing the level between none and partial (the maintainer's first idea), then settled between planned and none.

### D62 — In production versus live (announced) (2026-12-12)

- **Decision:** live splits in two. "In production" needs at least one cited proof beyond the provider's own announcement: a named client or user, a checkable post-quantum transaction, account or key on mainnet, or a released product anyone can use now. "Live (announced)" is the provider's own statement without such proof. Only cited sources count, never tests of our own.
- **Decided by:** the maintainer (names, evidence bar "any one verifiable proof", all categories, timing). The cryptography review added the precisions on certificates and on vendors versus custodians. Plan D62.
- **Why:** the maintainer wanted proof of production use, "not just a press release". For a custodian, that means a live client and post-quantum transactions it supports.
- **Status:** refined for chains by [D76](#d76--chains-released-tools-give-live-announced-2026-12-12) and [D81](#d81--production-needs-real-use-opt-in-is-enough-2026-12-13).

### D75 — First confirmation list for research and production (2026-12-12)

- **Decision:** the clear cases were accepted as listed. Item by item: Solana planned; Safe research; STM32 in production with the gap noted; Utimaco and Infineon live (announced) until a certificate or release notes are cited; THORChain research. Chains that are post-quantum by design with a running mainnet (QRL, Quantus, Cellframe, Abelian, Mochimo) are in production.
- **Decided by:** the maintainer. The level definitions' wording was accepted at the same time.
- **Why:** for THORChain, seven open, unmerged merge requests with every feature off by default, no statement and no date are the project's research, not a commitment ([D61](#d61--research-level-2026-12-12)). For post-quantum chains, the maintainer: "you can say it is production if the chain is running a mainnet".

### D76 — Chains: released tools give live (announced) (2026-12-12)

- **Decision:** for chains, a feature flag or released tools and SDKs give "live (announced)". "In production" needs real use by clients or users, or a running mainnet of a chain that is post-quantum by design. NEAR accounts became live (announced); Algorand stayed in production (a user wallet ships post-quantum accounts); Bittensor and Sui became live (announced).
- **Decided by:** the maintainer.
- **Why:** the maintainer: what counts is "if one of their client can use it in production or not"; tools and SDKs are extra proof that the chain supports the scheme, not proof of production use. The one NEAR mainnet use found was a demonstration.
- **Status:** the production clause was reworded by [D81](#d81--production-needs-real-use-opt-in-is-enough-2026-12-13).

### D77 — A custody arm takes its platform's levels (2026-12-12)

- **Decision:** when a provider's custody arm publishes nothing of its own, its custody row takes the levels of the provider's platform, and the cells say the statements are platform-wide. Fireblocks Trust Company got a custody row on that basis. DFNS got no custody row, only a cited sentence in the custody intro.
- **Decided by:** the maintainer, refining the Coinbase rule of [D45](#d45--coinbase-in-both-categories-2026-12-11).
- **Why:** the maintainer: "the level should be the same as for the row in wallet as provider". DFNS says it is not a custodian under MiCA, and its custody registration lapsed.
- **Alternatives considered:** a Fireblocks custody row at none (the maintainer's first answer).

### D78 — A "none" date is the date of the last search (2026-12-12)

- **Decision:** the About page states that a none cell's date is its last search, and that cells are re-checked when news arrives.
- **Decided by:** the maintainer, from the options of the first external review.
- **Why:** 51 of 135 none cells were last searched on 9 December; stating the rule was chosen over re-running every search.
- **Alternatives considered:** re-running the 51 searches.

### D79 — Level answers to the first external review (2026-12-12)

- **Decision:** Monad consensus planned, from the Monad Foundation's post of 9 December. Hyperliquid stays none, with its cell reworded. Trezor's device integrity in production, from its shop page. Ink accounts stay none, the cell stating OP Labs' Superchain-wide plan. Besu accounts research. Lido stays planned. The home page counts blockchains per layer, accounts and consensus apart.
- **Decided by:** the maintainer. For the other new levels of that batch, the maintainer raised no objection to the confirmation list.
- **Why:** the review showed that counting each chain at its better layer overstated readiness. Besu's work is a pull request on a devnet, in no release.

### D80 — Partial split into Partly live and Testing (2026-12-13)

- **Decision:** partial is replaced, on every page, by "Partly live" (in real use on mainnet or in a shipped product, but limited) and "Testing" (testnet, devnet, pilot, or released but not enabled). On the Blockchains page a Testing cell carries a tag: testnet, devnet, or released, not enabled. Sui consensus moved to planned.
- **Decided by:** the maintainer, after asking for research comparing a tag alone, a split alone and both. The assistant recommended both; the maintainer agreed.
- **Why:** "Partial" hid very different situations, and readers ask first whether something is on mainnet. A tag alone cannot be counted or sorted, and a pure testnet/mainnet split did not fit the rollup provers, custody or MPC rows. Sui's only source was pull requests opened on 8 December.
- **Alternatives considered:** a tag only (chosen first, then reopened by the maintainer); two levels without a tag; rewording the cells only.

### D81 — Production needs real use; opt-in is enough (2026-12-13)

- **Decision:** "In production" needs real use by users or customers, not one demonstration account. The clause "the chain's code makes the scheme mandatory" becomes "available on mainnet (opt-in is enough) with at least one checkable post-quantum account or transaction". NEAR accounts stay live (announced).
- **Decided by:** the maintainer, accepting the assistant's recommendation on the second external review.
- **Why:** the review found that NEAR's cell and the rule disagreed. Fixing the rule was preferred to promoting NEAR, since one demonstration account is not production. The "mandatory" clause could never be met by chains where the scheme is opt-in.

### D122 — Four levels settled after the expert review (2026-12-13)

- **Decision:** Liminal's infrastructure cell goes to none, since "PQC-ready" names no mechanism. Liquid's peg and consensus cells go to none, since Blockstream says only that it continues work on quantum-resistant pegs and consensus, with no scheme or date.
- Apple's Secure Enclave cell goes to live (announced): CryptoKit offers ML-KEM and ML-DSA key types for the Secure Enclave from the version-26 releases. This replaces the Apple part of D74.
- Utila's infrastructure cell stays live, because a hybrid post-quantum key exchange necessarily uses a post-quantum KEM.
- **Decided by:** the maintainer, choosing the experts' view; the Liquid consensus cell follows by the same reason (assistant, on the same source).
- **Why:** a level rests on a named mechanism or a dated, concrete plan (D56, D74); a word such as "ready" or "work on" is neither.

### D123 — How "Dilithium" maps to ML-DSA (2026-12-13)

- **Decision:** a plan dated after August 2024 that names Dilithium is listed under ML-DSA. A design written before FIPS 204, or one that names the round-3 Dilithium, lists no standard scheme; its parameters say what it uses.
- **Decided by:** assistant default from the cryptography review, accepted by the maintainer with the review's fixes.
- **Why:** Rootstock's and Flare's rows used the two readings; one rule keeps them and the Cellframe and Arbitrum rows consistent.

### D124 — Review points not applied (2026-12-13)

- **Decision:** these points of the two outside reviews are not applied.
- A gap indicator comparing the largest logical-qubit count with what Shor needs: it would be our own comparison (D27, D34), and the two counts measure different things.
- "Quantum-safe: yes" for SHRINCS, stateful-key risk and Falcon side channels: already on the site.
- A "what to use now" section: the Guidance page and the issuers' own guidance already serve it; the site does not advise.
- Azure Key Vault lowered from planned: its cell names a component and a date, which D56 and D74 require; the Intel row has neither.
- SoftHSMv2 on the HSM page: it is software, which D112 keeps off that page.
- "Non-public hybrid formats mean lock-in": our own analysis (D27).
- The Secure enclaves chain-support column stays: its n/a value was decided in D41 and D48, and each row's "uses" list already says what the chip is used for.
- "Blockchain-relevant curves" in place of chain support on HSMs & cloud KMS: classical curve support is outside the site's post-quantum scope (D41) and would need a source per vendor.
- Two optional extras of the Algorithms review are left out: RFC 10073's security sentence, not read in the RFC itself, and the NSA FAQ's FN-DSA "implementation errors" item, since algorithm pages cite only algorithm references and the FAQ is already a guidance reference.
- **Decided by:** the maintainer accepted the triages, which give these reasons.
- **Why:** each point is either already covered or would put our own analysis in place of a source.

### D126 — Levels for smallstep, Slush and Liquid consensus (2026-12-13)

- **Decision:** smallstep's certificates cell is planned: ML-DSA keys are merged on its main branch, in no release yet. Its TLS cell is testing: hybrid key exchange works in released versions only when switched on.
- Slush moves from none to planned: Sui's post-quantum page dates its post-quantum addresses to December 2026 (developer mode) and January 2027.
- Liquid's consensus cell goes to none with its peg (D122).
- **Decided by:** assistant defaults from the seats' reading of the sources, confirmed by the maintainer at the phase stop (2026-12-13).
- **Why:** merged but unreleased code is not released code, so it cannot be testing; an opt-in in released software is testing (D80).

### D129 — Guidance deadlines say required, proposed or encouraged (2026-12-14)

- **Decision:** each Guidance deadline says whether it is required, proposed or encouraged, in the authority's own word. MAS's dates are "proposed, not legally binding"; the `international` row's word is "encouraged", with the Cyber Expert Group's own "non-authoritative" quoted beside it.
- China's row says what official sources state: its own NGCC algorithms, the "current commercial algorithm system (ICCS)", and no published migration deadline, with the date searched. It links Saarinen's NGCC analysis for "several candidates broken".
- **Decided by:** the maintainer for China's wording (plan D39); the rest are assistant defaults the maintainer accepted (plan D2, D41).
- **Why:** the authorities word their dates differently, and the row keeps their words. "SM-series required today" was dropped because no source read supports it.

### D130 — What a bridge's "today" column lists (2026-12-14)

- **Decision:** a bridge's `today` lists the classical primitive the destination-chain contract checks. That is a signature scheme, or a pairing curve when the bridge's own verifier checks a pairing proof.
- A transaction signature counts when the signer's key is the bridge's custody key (THORChain, tBTC); a rollup proposer's does not.
- A bridge whose contract checks neither (fault proofs, an optimistic oracle, a STARK verifier, a custodian's mint role) keeps `today` empty, with a cited detail saying what it checks instead. The zk-rollup canonical bridges keep it empty and point to their Rollup proofs row.
- Each listed id is named in a detail citing pinned code with lines, or an official source when no verifier code is public.
- **Decided by:** assistant defaults the maintainer accepted with the plan (plan D29, D30); the custody-key clause by the maintainer from the triage (plan D47).
- **Why:** the Bridges review found the column empty on ten rows (plan D4).

### D131 — BN254 only after the verifier is read on chain (2026-12-14)

- **Decision:** a bridge whose ZK verifier sits behind an upgradable gateway lists `bn254` only after its verifier and live routes are read on chain.
- Across lists `bn254`: its SP1-Helios light clients route to Succinct's Groth16 verifiers on BN254. Tron's verifier accepts any proof, and BNB Chain still has a release-candidate (v4.0.0-rc.3) route live; the row says both.
- Base lists `bn254` too. Its live route is SP1 PLONK, ending in a BN254 pairing check; the Groth16 route is frozen.
- IBC lists `bn254` for IBC Eureka's SP1 light clients on Ethereum, and `bls12-381` for the Cosmos Hub's light client of Ethereum's sync committee.
- **Status:** extends D130 to Base, a canonical rollup bridge whose own contracts check a ZK proof (contract review F12).
- **Decided by:** the maintainer ("BN254 after chain reads", plan D45). The IBC `bls12-381` entry comes from a seat's chain read; the maintainer chose to keep it ("Keep bls12-381", plan D58).
- **Why:** the verifier behind a gateway can change, so only the deployed route shows the curve checked.

### D132 — Levels of the new bridge rows (2026-12-14)

- **Decision:** NEAR's Omni Bridge is planned. NEAR's roadmap (Aug 2026) names it for checking other chains' post-quantum signatures in 2027; the row says the outbound MPC signatures have no timeline.
- WBTC is none: its 2027 move off revealed public keys keeps classical keys.
- The Avalanche Bridge has an empty `today`, since Ava Labs names no scheme; cbBTC links to Coinbase's custody row.
- **Decided by:** assistant defaults from the seats' reading; the NEAR level confirmed by the maintainer ("Planned", plan D53).
- **Why:** a level rests on a named mechanism or a dated plan (D56, D74).

### D145 — Taurus's infrastructure cell goes from partly live to planned (2026-12-14)

- **Decision:** Taurus's custody Infrastructure cell moves from partly live to planned.
- Its source says Taurus-PROTECT runs on quantum-ready HSMs, that its policy defines ML-DSA, SLH-DSA, ML-KEM and hybrid modes, and that its HSM signing supports every post-quantum family. None of these says a post-quantum algorithm is in use. Its "quantum-safe" backups name no algorithm, and symmetric encryption alone would qualify.
- Planned rests on the algorithms the policy names (D74); Taurus's public SDK has no post-quantum code.
- **Decided by:** the maintainer, who found the level overstated, choosing the assistant's recommendation.
- **Why:** partly live needs real use in a shipped product (D80); capability and policy statements are not use.
- **Status:** the cell (now Keys, D163) moved to testing in [D170](#d170--a-vendors-demonstration-stays-below-a-customer-pilot-taurus-at-testing-2026-12-15), after Taurus's Arc mainnet pilot.

### D163 — Provider pages: Keys, Chain support and TLS transport (2026-12-15)

- **Decision:** the five provider pages (custody, MPC and wallet infrastructure, exchanges, HSMs and cloud KMS, secure enclaves) split each row into Keys, Chain support and TLS transport. Software key management keeps Keys and Certificates and gains TLS transport.
- Transport is shown but not counted in a row's summary, which is its most advanced counted layer. A key exchange never counts for Keys.
- A transport cell is a level with references, `na` with its reason for a product with no network connection of its own, or `none` ending with "No post-quantum key exchange documented on its own pages (searched <date>)".
- Every transport cell says which link it covers: a hybrid TLS key exchange protects the recorded traffic of that connection, not signatures, authentication, stored keys or the link past the edge.
- **Decided by:** the maintainer (plan #71 approved with its defaults, 2026-12-15).
- **Why:** keys and connections were mixed in one column, so a hybrid TLS key exchange could read as protection for keys.
- **Alternatives considered:** a fourth column for internal links; counting transport in the summary.

### D164 — Level changes picked after the expert review (2026-12-15)

- **Decision:** the seats had applied the lower reading where sources were split. After the review, the maintainer raised these cells by the About page's level rules:
  - Anchorage, Binance, Bybit and Coinbase (exchange) keys: none to planned.
  - KuCoin transport: research to testing, since its post-quantum gateway is open to the public on a test domain.
  - Google Confidential Space: keys none to planned and transport none to production, once Google's own pages showed it is one of its Confidential Computing offerings and its attestation tokens come from a googleapis.com endpoint.
- Each text keeps on-chain signing out of the dates, which cover the company's own systems.
- **Decided by:** the maintainer (the review pick, 2026-12-15).
- **Why:** each source names a scheme, a component or a date for the company's own key or signing systems, which meets "planned" as the About page defines it.
- **Alternatives considered:** keeping the lower readings.

### D170 — A vendor's demonstration stays below a customer pilot; Taurus at testing (2026-12-15)

- **Decision:** Taurus's custody Chain support cell moves from none to testing, and its Keys cell from planned to testing; its TLS transport cell stays none.
- On 15 Dec 2026 Taurus said it had executed transactions on Arc mainnet with Swissquote through Taurus-PROTECT. The chain shows one ERC-4337 smart account whose two transfers (0.1 and 10 USDC) were each checked with an SLH-DSA-SHA2-128s signature by Arc's built-in verifier.
- Rule for custody rows: a demonstration by the vendor alone stays below a pilot with a named customer, which is testing ("a pilot with customers" in the custody legend). Fireblocks' Chain support cell, whose only post-quantum use is its own NEAR demonstration account, therefore stays planned.
- The criterion is written where readers see it, at the maintainer's request: the Chain support legend of the custody and MPC & wallet infrastructure groups says that a pilot needs a named customer, naming both cases, and both Fireblocks cells say why theirs does not meet it.
- Not partly live: one account a day old and two small transfers are a pilot, not real use ([D81](#d81--production-needs-real-use-opt-in-is-enough-2026-12-13)). Keys stay at testing rather than live (announced): Taurus's "clients can use post-quantum signatures today" gives no scope, and where the key is held rests on Taurus's word.
- The on-chain reference (CU-0150) cites the transactions and read-only calls: the signature check replayed, and the upgrade beacon's owner. The account's source code is not verified on the explorer, so the cell says so and draws nothing from that source ([D133](#d133--on-chain-reads-as-sources-2026-12-14)).
- Taurus's `hsm_vendors` stays empty: Taurus names Thales, not a product.
- **Decided by:** the maintainer (2026-12-15), choosing the option both expert reviews recommended, and keeping the difference with Fireblocks.
- **Why:** the reason given with the chosen option: the custody legend defines testing for chain support as a pilot with customers, which a named bank's mainnet pilot meets, while a vendor's own demonstration names no customer.
- **Alternatives considered:** partly live for both cells (the first draft); Keys at live (announced); Fireblocks raised to testing to match.

### D171 — Solana stays planned after its 14 December update (2026-12-15)

- **Decision:** Solana's Accounts and Consensus cells stay planned. The 14 Dec update named the consensus upgrade (Quantumglow) and three proposals (SIMD-0759, SIMD-0742, SIMD-0714), and reported post-quantum signing by application programs on mainnet (Squads) and on devnet.
- SIMD-0759, which would let ML-DSA-44 signers sign and pay fees, is an open pull request at status Idea with no feature gate; the protocol still accepts only Ed25519 transaction signers. Squads, Blueshift's Vector and STARKraft are application programs, not the chain's account layer.
- The devnet "PQ DeFi" program is mentioned in a detail only.
- The Consensus path step no longer says that hash-based signatures replace the elliptic-curve ones: Solana says only "PQC", and Anza's prototype uses hash-based votes with Falcon-512 for blocks and gossip.
- **Decided by:** the maintainer (2026-12-15), choosing the option both expert reviews recommended.
- **Why:** the reason given with the chosen option: testing (devnet) for the Accounts layer needs a protocol feature on devnet ([D80](#d80--partial-split-into-partly-live-and-testing-2026-12-13)), and signing checked by an application program does not meet it.
- **Alternatives considered:** Accounts at testing (devnet), on the Foundation's statement that post-quantum signing powers swaps, transfers and app upgrades on devnet.

### D172 — Arc, Circle and CCTP keep their levels after Circle's 14 December targets (2026-12-15)

- **Decision:** Arc's Accounts cell stays partly live and its Consensus cell planned; Circle (Stablecoins) and Circle CCTP (Bridges) stay planned.
- Circle's 31 Mar 2027 target covers its most sensitive keys (administration, minting, custody), not the contracts' on-chain checks. ML-DSA-65, EIP-8141, EIP-8151 and the PQ Key Registry are plans, and so is everything Circle's whitepaper adds; the precompile's use on mainnet was not checked, so nothing supports production.
- EIP-8151 is described from the draft itself, which keeps ecrecover ECDSA-only and restricts it for accounts that hold code. Circle's phrase "process post-quantum signatures" is never used in the site's voice.
- Arc gets an upgrade path, since its docs give an ordered roadmap ([D167](#d167--upgrade-paths-on-chain-rows-2026-12-15)), with Circle's PQ Key Registry under "Keys that never move". The test that lists the chains with a path now includes Arc.
- A review remark that Arc Privacy's X-Wing and X25519MLKEM768 cover key agreement only, with certificates and signatures still classical, was left off the site: it is the reviewer's reading, not the source's ([D27](#d27--sources-only-no-hypotheses-of-our-own-2026-12-11)).
- **Decided by:** an assistant default, following both expert reviews (cryptography and smart contracts), reported to the maintainer on 2026-12-15.
- **Why:** a dated target for a named component is planned ([D56](#d56--how-levels-are-assigned-2026-12-11)); nothing new is live.

### D175 — "Ready for users": a cited checklist beside the level (2026-12-15)

- **Decision:** each chain whose accounts are live or in production gets a "Ready for users" block in its Details, and the accounts cell shows "Ready for users: n of m".
  - Four criteria: a wallet app, an explorer, a migration path, and an exchange or custodian already on this site.
  - Each criterion is "yes" or "no" with a source, "not found" with the date searched, or "not needed" for migration on a chain post-quantum from genesis.
  - n counts the "yes" answers; m leaves out "not needed".
  - The block says it is not a level, a rating or a recommendation.
- **Rulings on the evidence:**
  - A command-line tool is not a wallet: Bittensor's and Sui's wallets are "no", naming the tool.
  - Bittensor's migration is "no": a prototype is not a path.
  - Abelian's exchange is "not found", noting that MEXC listed it before.
  - An explorer that shows the post-quantum account type counts as "yes" (AbelScan, CFSCAN).
- **Why:** the maintainer chose a strict, end-user view; the plan keeps the checklist beside the levels and changes no level.
- **Alternatives considered:** lenient criteria; a new table column; a separate section on the page.
- **Decided by:** the maintainer (the strict criteria and the four rulings); "not needed" and the m count were assistant defaults the maintainer accepted. Plan #72 D17–D19.

### D188 — A stronger classical curve is never shown as post-quantum progress (2026-12-17)

- **Decision:** moving a curve-based component to a larger or stronger curve is recorded as classical hardening, never as movement on the post-quantum levels. Where a project announces such a move, the row says in terms that the step is classical, and the level does not change because of it.
- **Why:** several projects answered the December 2026 BN254 advisory by migrating to BLS12-381, and one described that migration in the same breath as a 2027 post-quantum target. A reader scanning levels would otherwise read a classical repair as progress toward the thing this site tracks.
- **Alternatives considered:** a separate "classical strength" column, rejected for now as a second scale competing with the levels, of which the site keeps one ([D71](#d71--the-first-level-scale-and-a-dated-none-2026-12-09) and the entries that extend it); and silence on classical moves, rejected because projects announce them as security news and a reader meets them anyway.
- **Decided by:** an assistant default applied across the SP1, Scroll and Bitcoin entries in plan #73; awaiting the maintainer's confirmation.

### D221 — How a "none" channel cell is written when the mechanism is known (2026-12-17)

- **Decision:** a channel or transport cell at `none` names the classical mechanism where the project documents it, cited to the project's own source pinned at a commit. Where nothing is published about the mechanism, the bare "nothing published" form stays, with the date it was searched.
  - **Two rows already read this way.** Bitkey records an NFC secure channel using X25519 and an app-to-server Noise channel using P-256, and GridPlus records requests encrypted with AES-256-CBC under an elliptic-curve Diffie-Hellman key on P-256. Each is cited to the project's own code at a pinned commit.
  - **The standard is that source, not a marketing page.** A sentence calling a link "securely encrypted" is not the same claim and does not satisfy this.
- **Why:** the level alone cannot separate the two statements it carries. Both are "no published plan found" under the legend, but one means a classical key exchange exists, is described, and has no post-quantum plan, while the other means nothing is published at all. A reader cannot tell them apart from the level, and the better-evidenced of the two looks identical to the vaguer one.
- **What has not been reviewed, stated so this entry does not claim a reach it has not got:** the convention governs cells written from here on. **12** `none` cells sit in the Hardware wallets channel column, and **47** more in the transport columns of Custody (17), Exchanges (15), HSM and cloud KMS (7), MPC wallets (6), Enclaves (1) and Software key management (1). **None of the 59 has been reviewed against this convention.**
- **Promoting a row is research, not rewording.** The two rows above read correctly because someone read those projects' source and cited a file at a commit; every other `none` channel cell cites nothing at all. Six rows are researchable the same way — Trezor, Jade, BitBox, Coldcard, Tangem and Keystone — and each promotion would add a new positive cryptographic claim to a public tracker, so they are a named task rather than a tail-end edit.
- **Interaction with [D219](#d219--the-channel-layer-turns-on-whether-a-key-exchange-exists-not-on-whether-the-device-is-air-gapped-2026-12-17):** a cell cannot be promoted before settling whether the device has a channel at all. NGRAVE Zero and SafePal S1 pass transactions by QR, and Tangem's cards work over NFC, so some may belong at `na` rather than `none`. D219 requires that to be checked per device and never inferred from the device's marketing category.
- **Alternatives considered:** a tenth level splitting the two meanings, refused because it would make every category carry a distinction only one column needs, and because both cases genuinely are "no plan"; and rewording the 12 in-scope cells now, refused because six of them need a source that does not yet exist in the data.
- **Decided by:** the maintainer's reviewer, under the standing latitude to change a rule where that improves the site. The scoping to one column with the remainder recorded as unreviewed is an assistant judgement, made after a survey of all 59 cells.


### D235 — Level calls on the twelve chains added on 18 December 2026 (2026-12-18)

- **Decision:** the cases the existing rules did not settle on their own were decided as follows.
  - **Nervos (CKB) accounts: In production.** The SPHINCS+ lock script is deployed on CKB mainnet, opt-in, and a wallet anyone can install creates addresses that use it. That is [D81](#d81--production-needs-real-use-opt-in-is-enough-2026-12-13)'s bar met the way Algorand's row meets it: a released product beyond the chain's own announcement, not one demonstration account.
  - **SKALE accounts: Testing, tagged "released, not enabled".** The ML-DSA precompiles are merged and shipped in a `5.4.0-develop.0` pre-release, inert until a chain sets its activation timestamp.
  - **Celo accounts: None.** Celo's own post says it "will be PQAI ready by the end of H1 2027" and names no scheme, layer or mechanism, which [D122](#d122--four-levels-settled-after-the-expert-review-2026-12-13) already settles: a word such as "ready" is not a level.
  - **Alephium accounts: None, as a stated position.** Its FAQ answers the question outright and names no scheme and no date, so the level is the same as a searched negative, but the row says a position was published rather than that nothing was found.
- **Why the SKALE call is the weakest of the four, stated so a reader can disagree with it:** the legend's Testing covers "released software not yet switched on", and the two rows that carry that tag today (Cosmos SDK v0.55, Canton 3.7.7) are stable releases, not development pre-releases. Merged code with tests, documentation and an activation switch is more than "on a roadmap", which is what Planned says, so Testing was chosen as the nearer of the two. **This one is the maintainer's to confirm or overturn.**
- **Why Celo keeps no dated milestone:** entering "end of H1 2027" as a date would put Celo in the dates to watch with no mechanism behind it, which is the overstatement [D214](#d214--crossmints-stellar-signers-are-live-and-three-smart-wallet-rows-name-their-scheme-2026-12-17) refused for a company target. The statement is recorded in the milestone's text and in a detail, without a date.

- **Alternatives considered:** Partly live for Nervos, refused because [D80](#d80--partial-split-into-partly-live-and-testing-2026-12-13)'s "limited" describes a scheme in restricted use rather than an opt-in one with a wallet, and D81 says opt-in is enough; Planned for SKALE, as above; and Planned for Celo, refused under D122.
- **The Nervos call was re-opened and re-tested on the code**, which is recorded separately in [D239](#d239--nervos-stays-in-production-after-the-call-was-re-tested-on-the-code-2026-12-18).
- **Decided by:** an assistant, applying D62, D76, D80, D81, D122 and D214 to evidence read from each project's own sources. The SKALE and Nervos calls are flagged above for the maintainer.


### D247 — The Bitcoin row follows the proposal to Waystone, and keeps the superseded design as dated history (2026-12-18)

- **Decision:** the Bitcoin `accounts` cell now records Waystone, the 17 December revision of the 7 December design, and cites the authors' own thread as `CH-0995`. The cell names what the revision changed: one leaf type rather than two, a prefix byte selecting the key type, no standalone secp256k1 option, and no activation date.
- **The detail dated "7 Dec" was deliberately left unchanged.** It is an accurate record of the design as published that day, and the row now carries both, each with its date. Rewriting it would have erased the history the revision is a revision *of*.
- **Why:** the authors dropped the Tripwire and the expected disabling of the elliptic-curve path after push-back, so backup post-quantum branches became optional where they had been required. A reader deciding whether Bitcoin has a migration path needs the current shape of the proposal, not the first one.
- **One supported combination carries no post-quantum protection at all** (secp521r1 alone), so the proposal covers a classical break of secp256k1 as well as a quantum one. The cell says so, because a reader who assumes every option in a post-quantum proposal is post-quantum would be wrong.
- **`as_of` moved to 2026-12-18 under [D220](#d220--a-references-date-is-not-evidence-that-a-row-was-re-checked-2026-12-17):** the project's own channel was read again on that date and what was found is recorded. This is the positive case D220 states, not a metadata correction.
- **Citation checked.** The earlier thread's edit points at a topic id that does not resolve, while the thread cited here resolves, carries the matching title and date, and links back to the earlier design thread. The citation was verified against the live thread rather than taken from the link.
- **Alternatives considered:** replacing the 7 December detail with the new one, refused because the row would then assert that the current design was published on a date it was not; and waiting for a Bitcoin Improvement Proposal before recording anything, refused because the row states that Waystone has no proposal of its own, no code and no activation date, which is itself the finding.
- Decided by an assistant from sources the maintainer supplied, and accepted.

### D239 — Nervos stays In production after the call was re-tested on the code (2026-12-18)

- **Decision:** the Nervos accounts row keeps **In production**, and it no longer rests on the documentation page's "Live on Mainnet" table. It now cites the repository's own dated deployment record and the external audit of the code that was built for mainnet.
- **Why the call was re-opened:** a deployment a project announces about itself is what [D62](#d62--in-production-versus-live-announced-2026-12-12) asks for proof *beyond*, and no announcement post was ever linked, so the row was re-opened rather than left resting on a self-published "Live on Mainnet" table.

- The row now cites the repository's **dated deployment record** — the transaction hash, data hash and type id, recorded 13 January 2026 — so the code cell can be checked against a mainnet node without taking the project's word for anything.
- It also cites the **external audit** of the sources built for mainnet, one Minor finding, acknowledged. An audit shows the code exists and was reviewed; it is not proof of use.
- **The level therefore rests on the wallet**, a released desktop application for three operating systems with a public demo, and an external audit of its application code, under [D76](#d76--chains-released-tools-give-live-announced-2026-12-12).
- **One piece of evidence was deliberately left out.** An on-chain query of our own found live cells under the lock, which would settle the question directly; D62 says only cited sources count, never tests of our own, so it is neither cited nor relied on.
- **Where this could still be wrong:** no cited source names a user or a spend. A reader who reads D81's "at least one checkable post-quantum account" as needing a citation of its own, rather than a wallet that makes such accounts, should read this row as Live (announced). **It is the second call on this change that is the maintainer's to overturn**, after SKALE.
- **A figure that looked inconsistent is not.** The lock supports all 12 parameter sets while the project's benchmark table has six columns; the 12 are two hash functions by three security lengths by two optimisations, and the table's rows are three implementations rather than parameter sets.
- **The row's `as_of` is the date the sources were read**, not the documentation page's "last updated", which carries no publication date to anchor it.
- **Decided by:** an assistant, re-testing its own earlier call at the maintainer's request. The reversal paragraph above is written so the call can be overturned without re-doing the research. Level context is in [D235](#d235--level-calls-on-the-twelve-chains-added-on-18-december-2026-2026-12-18).

### D238 — Eight chain rows checked against a missing-announcements report, and the five claims it got wrong (2026-12-18)

- **Decision:** a report listing post-quantum announcements the Blockchains rows do not mention was treated as a lead list, never as a source. Every claim was re-checked against the project's own publication before anything entered a row, and five were not applied because the check contradicted them.
- **What was applied, with the level and the rule behind it:**
  - **Provenance accounts and consensus: None → Planned.** The whitepaper the earlier row said it could not find does exist, and sets three phases: Q1 2027 foundation, Q2 2027 consensus migration at two-thirds of voting power, account migration from Q2 2027. ML-DSA-65 for signatures, ML-KEM for transport on a parallel track, SLH-DSA named only as a fallback.
  - **Dash consensus: None → Planned.** Dash Core Group published a two-release plan and opened a draft DIP for ML-DSA masternode keys, so the "no plan found" sentence is superseded.
  - **TON accounts: Planned → Partly live.** TEP-911 is Active, and two wallets ship the registration on mainnet. [D80](#d80--partial-split-into-partly-live-and-testing-2026-12-13)'s "in real use on mainnet **or in a shipped product**, but limited" is met on the second limb, and the cell is limited on both counts the legend names: it is optional, and one part is still classical, since spends remain Ed25519.
  - **Not In production**, because [D81](#d81--production-needs-real-use-opt-in-is-enough-2026-12-13) asks for at least one checkable post-quantum account or transaction and no registration was found (searched 2026-12-18).
  - **Cardano, Ethereum, Monero, Dogecoin:** text and details only, no level moved.
- **The five claims the check contradicted, recorded because the maintainer asked for them by name:**
  - **Solana's "date conflict" does not exist.** The report read our Feb 2027 against the Foundation's update of 14 Dec. Our date comes from Anza's update of 17 Dec, which is later, and the row already says it supersedes the earlier one. Every "new item" the report listed as missing was already in the row.
  - **Monero's roadmap was already cited.** The research issue the report presents as missing is the row's own source for the three-step order.
  - **Dogecoin's phase 1 was already in the row**, schemes included. What was genuinely new is the phase 2 opcode posted for discussion on 3 Dec.
  - **Zcash's ZIP numbers are not in conflict.** ZIP 273, ZIP 274 and ZIP 280 are three different drafts, and the row already cited all three correctly.
  - **Avalanche's "Quill" was not applied.** No publication by Ava Labs was found (searched 2026-12-18), and a media report alone does not move a level; the row records the absence with that date.
  - **The report's three-stage description of Cardano's credential-migration draft is of a superseded version.** The draft was restructured on 16 Dec 2026 into two stages, PQ Readiness and PQ Enabled; "Availability, Governance Cutover, Stake Cutover" now survives only in outdated review hunks. This one was carried into the row before it was checked, and corrected on the same day.
  - **Dash's "15 Mar 2027" appears in no Dash source**, and the announcement's own timeline names "January" and "February" **with no year** (its dated table is an image). So the row names the two releases without a year and carries **no dated milestone**, rather than inferring 2027.
- **A ✅ in the report means the source responded, not that anyone read it.** Both Provenance sources were marked confirmed, yet one returns HTTP 403 to a plain fetch and the other is a PDF. Read properly, both hold up in full — but the mark could not have known that, so every other ✅ was re-checked by reading the claim in the source rather than by the source loading.
- **A blocked page is not an unverifiable one.** The Solana update (HTTP 429) and the Figure release (HTTP 403) were both read through the browser extension, and the Provenance plan's text layer extracts locally with `pdftotext`. Reading them changed one conclusion into a confirmed one: the 14 Dec page does target 31 March 2027, which is exactly why our later Feb 2027 date, taken from Anza's 17 Dec update, is the right one to carry.
- **Why Cardano keeps no dated milestone** although a roadmap with stages and years was presented: the minutes record that no formal governance or technical decision was taken at that session, and the stages are a programme, not a scheduled mainnet activation. Entering a date would put Cardano in the dates to watch on the strength of a briefing, which [D214](#d214--crossmints-stellar-signers-are-live-and-three-smart-wallet-rows-name-their-scheme-2026-12-17) and [D235](#d235--level-calls-on-the-twelve-chains-added-on-18-december-2026-2026-12-18) both refused in the same shape.
- **Two tests were rewritten rather than relaxed.** `test_new_rows` asserted Dash's consensus was `none` and that its accounts cell began "Dash Platform identity keys only". Both became untrue, so each now asserts the facts that hold the new level in place — the two releases, that migration is voluntary, and that Platform's identity keys survive as a detail — and the old wording is recorded in the test's docstring.
- **Alternatives considered:** taking the report's suggested levels, refused because the ladder has to be applied to the evidence rather than to a summary of it; citing the aggregator for the items whose primary could not be found, refused under the project's primary-source rule; and dropping the two stale assertions instead of rewriting them, refused because it would leave the row unguarded.
- **Two things seen on the way, recorded because they will recur.** The Intersect minutes page carries a block addressed to automated readers, pointing at an index file and at Markdown versions of its pages; it was read as data and not acted on. And a Dash pull request body carries an AI co-authorship trailer, which is upstream's business and not a signal about the proposal's standing.
- **Decided by:** an assistant, verifying a report the maintainer asked to have double-checked, and applying D62, D80, D81 and D214 to each project's own sources. Every source behind a level change was read in full; where one was blocked, it was read through the browser rather than reported as unavailable.


### D246 — Solana stays planned after edgenet, and the tag is the reason (2026-12-18)

- **Decision:** Solana's Accounts and Consensus cells stay `planned` after Anza's 18 December announcement that post-quantum transactions are live on edgenet. The row records edgenet, the merge of SIMD-0759 and their limits, and `as_of` advances to 2026-12-18 because this was a real re-review ([D220](#d220--a-references-date-is-not-evidence-that-a-row-was-re-checked-2026-12-17)).
- **What is new, and it is not nothing.** Anza says a v2 transaction signed by an ML-DSA-44 key needs no Ed25519 fee payer on edgenet, a public test cluster running Agave (CH-0996). That is the native signer of SIMD-0759, not signing checked by an application program — which is exactly the thing [D171](#d171--solana-stays-planned-after-its-14-december-update-2026-12-15) found missing on 15 December. It also delivers the public cluster Solana Developers promised on 16 December.
- **Why it still does not reach Testing: the tag cannot be written honestly.** [D80](#d80--partial-split-into-partly-live-and-testing-2026-12-13) requires a Testing cell on this page to carry one of three tags — testnet, devnet, or released, not enabled. edgenet is none of them. It is not Solana's standing testnet, which is a different named cluster; it is not devnet, where the only post-quantum signing is still done by application programs; and it is not released software, because every node runs a developer's personal fork of Agave rather than a release. A level whose required tag would have to be inaccurate is the wrong level.
- **The cluster is also temporary.** Its own page gives a seven-day time to live from 17 December and its own genesis hash, so it is a fresh chain that is expected to be gone by about 24 December. Banking a level on an artefact that will not exist next week would have to be undone, and undoing a level is worse than waiting a week to raise one.
- **SIMD-0759 was merged on 18 December, and that means less than it sounds.** The document is now in the proposals directory, but it still reads `status: Idea` and its feature key is still the placeholder text (CH-0998). Merging the pull request published the design; it did not accept the proposal or gate the feature. The row said "Idea, open pull request" and now says merged with no feature key, which is a correction either way.
- **The case for moving it, recorded because it is strong and will be made again.** D171's stated test was "a protocol feature on devnet", and the protocol feature now exists and anyone can exercise it. A reader who weighs the substance over the word "devnet" would put Accounts at Testing today. This entry rests on the tag and on the cluster's seven days, not on a claim that nothing has changed.
- **What would move it, so the next person does not redo this.** Any one of: the typed signer reaching Solana's standing devnet or testnet, which would make the tag true; the feature shipping in an Agave release behind a flag, which would be "released, not enabled"; or SIMD-0759 reaching Accepted with a feature key. The first of those is the likeliest and would settle it on its own.
- **The timeline did not move again.** The announcement names no date and does not revisit the February 2027 target that [D222](#d222--a-page-dated-by-the-build-says-so-instead-of-promising-dates-that-are-still-ahead-2026-12-18) governs the wording of. A second move in two days was looked for and not found, which is worth recording as a negative result.
- **What was not read:** the post is the first of a thread, and the rest of it could not be read without signing in to X, which this site does not do. The verdict rests on the first post and on the cluster's own page, both of which are cited.
- **Decided by:** the assistant, as a verdict on new evidence against the maintainer's own test in D171. Because D171 was the maintainer's decision and the case for moving is strong, this one was recorded as awaiting the maintainer's confirmation rather than settled. **Confirmed by the maintainer on 2026-12-23**, after the case was made again twice in one morning and the cluster's own `info.json` was read through a browser: `status: running`, `ttl: 7d` from 2026-12-17T19:50Z, so it expires 2026-12-24T19:50Z. The seven-day claim in the row is therefore verified rather than assumed, and the entry's second reason now rests on evidence rather than on the tag alone ([D352](#d352--the-testing-where-vocabulary-stays-at-three-values-and-edgenet-is-why-2026-12-23)).

### D251 — Avalanche accounts move to testing after Quill, and a searched-absence claim is withdrawn (2026-12-18)

- **Decision:** Avalanche's Accounts cell moves from `planned` to `testing`, tagged `testnet`. Consensus stays `none`. `as_of` moves to 2026-12-18, the day the project's own page was read ([D220](#d220--a-references-date-is-not-evidence-that-a-row-was-re-checked-2026-12-17)).
- **What changed:** Ava Labs published Quill on its own blog on 17 December: an ML-DSA (FIPS 204) verification precompile, plus an immutable Quill Verifier contract that an existing ERC-1271 smart account, such as a Safe v1.5.0 multisig, can add as an owner. It is running on a dedicated Avalanche testnet L1, and the page invites people to trial it (CH-0999).
- **Why this reaches Testing where Solana's edgenet did not.** [D80](#d80--partial-split-into-partly-live-and-testing-2026-12-13) requires a Testing cell on this page to carry one of three tags, and here `testnet` can be written truthfully: it is a testnet, it is open, and it has no stated expiry. [D246](#d246--solana-stays-planned-after-edgenet-and-the-tag-is-the-reason-2026-12-18) held Solana at `planned` for the opposite reason — no tag fitted a seven-day cluster running a personal fork. The two entries use the same test and reach different answers, which is the test doing its job rather than two different standards.
- **The precedent that settles it:** `polygon-pos` is the same shape — ML-DSA verification for smart contracts and smart accounts, live on a devnet, nothing on mainnet — and it sits at `testing` with the tag `devnet`. Holding Avalanche at `planned` for the same facts would have made the ladder mean different things on two rows.
- **What the level does not claim.** It is not on Fuji, Avalanche's standing public testnet, and not on any mainnet. Ava Labs says the implementation is *ready for* external auditing, so it is unaudited. Reaching the C-Chain needs an ACP and a validator vote, and neither has begun.
- **A searched-absence claim is withdrawn, not annotated.** The row said a media report described this work and that no Ava Labs publication of it was found, searched 18 December. That sentence became false the same day. It is rewritten to say the row previously claimed the absence and that the project's own page answered it, rather than leaving the claim standing with a new citation beside it. **A claim that we looked and found nothing is a claim about our own searching, so when it is answered the honest repair is to withdraw it in the row where a reader will meet it.**
- **Two other absences re-tested rather than left.** "No scheme named yet" is now wrong and is rewritten: the scheme is ML-DSA, with scaffolding Ava Labs says it is extending to SLH-DSA, and the row gains both scheme tags. "No release date" survives, because the page gives a sequence — audit, then benchmarking, then network upgrades — and no date.
- **The ACP absence was re-checked at the source, not assumed.** The index holds 36 entries and none is post-quantum, read on 18 December; Ava Labs' own page agrees, in saying the C-Chain route will go through an ACP. An absence claim that stays in a row should be re-read when the row is, which is why it carries a fresh date.
- **What the page claims but does not let anyone check, recorded in the row.** It asserts a Lean proof that a Verifier never accepts an unauthorised signature nor locks an account out, and links no proof artefact and no repository. It names no endpoint, chain id or explorer for the testnet L1. So the level rests on Ava Labs' own statement that the thing is running and open to trials, which is what a `testing` level normally rests on, but a reader should be able to see that it is a statement rather than something checked here.
- **Alternatives considered:** leaving Accounts at `planned` because the work is on a purpose-built L1 rather than Fuji, refused because the tag is still truthful and `polygon-pos` sets the precedent; moving to `live`, refused because the legend wants it available now on the thing being levelled, and a testnet L1 is not that; adding Quill as a detail and touching nothing else, refused because it would leave a false sentence in the row.
- **Decided by:** the assistant, on the project's own publication handed over by the maintainer. The level move was recorded as awaiting the maintainer's confirmation, as a level change on a row that had been settled. **Confirmed by the maintainer on 2026-12-23**, together with D246. The pair was confirmed as written precisely because they disagree: the same test applied to Avalanche's open testnet and to Solana's expiring fork cluster reaches opposite answers, which is what this entry claims and what the confirmation endorses.

### D255 — Sui stays live after the ecosystem recap, because capability is not use (2026-12-18)

- **Decision:** Sui's Accounts cell stays `live`. `as_of` moves to 2026-12-18, the day the chain was read again. The 15 December reading in the row is left exactly as it was, with the new reading beside it.
- **Why the level could have moved.** `production` needs use with proof beyond the provider's own announcement ([D62](#d62--in-production-versus-live-announced-2026-12-12)). Sui's recap of 18 December says four ecosystem apps added post-quantum support within a week, which is exactly the shape of evidence that would carry a row from `live` to `production` if it were use.
- **Why it did not.** Badging a transaction displays one that already exists, and accepting a signature through an API says an app would take one if offered. **Neither is a record that anyone signed anything.** The recap gives no count of post-quantum transactions.
- **What the chain says, which is the part that settles it.** Both launch accounts are still dormant, read on 18 December: the 10-of-10 multisig sent exactly 140 transactions in nineteen minutes on 9 December and nothing in the nine days since; the single-key example sent 10 that morning and nothing since. **The only post-quantum activity on Sui mainnet that can be found is still the launch demonstration.**
- **A negative result that is worth recording, because it bounds the method.** Sui's GraphQL service has no filter by signature scheme, so sampling is the only way to look, and sampling is not good enough: 500 transactions sampled inside the multisig's own 9 December window contained none of its 140, because that burst ran at one transaction every eight seconds against a chain doing about 155 a second. **So a sample finding nothing is not evidence that there is nothing** — and the row should not be read as claiming it is. Checking named accounts is the instrument that works.
- **Two tensions the recap was read against and did not settle.** It repeats ML-DSA-65 for transaction signatures only, so the contradiction between Sui's page naming ML-DSA-44 for blocks and checkpoints and the code's ML-DSA-65 stands. It does not mention SLH-DSA, so the vaults work that the newer page dropped is neither restored nor explained. **Both are recorded as still open rather than quietly dropped.**
- **Alternatives considered:** moving to `production` on the recap, refused because a provider's own post cannot supply the independent proof `production` asks for, and because what it describes is readiness; rewriting the 15 December reading in light of the new one, refused because it records what the chain said that day, which stays true.
- **Decided by:** the assistant, on reads of Sui's public mainnet GraphQL service. The maintainer has not reviewed it.

### D270 — BNB Chain's accounts layer moves to Testing on the chain's answer, not the announcement (2026-12-21)

- **Decision:** the BNB Chain (BSC) accounts cell moves from Planned to **Testing (testnet)**, because the Hooke hard fork activated the post-quantum verification precompiles on the Chapel testnet on 21 December 2026 at 06:30 UTC. Consensus stays Planned: nothing moved there, and a transfer demo says nothing about validator votes.
- **What settled it was the chain, not the post.** Reading Chapel at block 149,815,341 the same evening, the precompiles at `0x71` and `0x72` return a 32-byte word where an unused address returns nothing, and on mainnet all three return nothing. That was read on three nodes, two of them BNB Chain's own, running two different client implementations.
- **Why the chain had to be read.** The blog post the maintainer sent is dated 11 December, describes `ML-DSA-44` rather than the `ML-DSA-65` the draft moved to on 17 December, and tells the reader to run "a local node at 127.0.0.1". A demo against a local node is not a public testnet, and on its own it would not have supported the level. The project's own developer account separately says transfers now work on the testnet, which agrees with what the chain shows.
- **Two things disagree with the chain and were recorded rather than smoothed over.** BEP-0736 is still marked `Status: Draft` although it is merged to master and live, and BNB Chain's own announcement page still files Hooke under "Upcoming" with the activation in the future tense. Where a project's pages lag its chain, the row follows the chain and says that the pages differ.
- **The mainnet date is unchanged.** Both the announcement page and the client release still say mid to late January 2027, and the release states that mainnet is not scheduled in it. Nothing in these sources firms or moves that.
- **Old keys are not retired**, which the row now says: a post-quantum smart account is a new account that funds must be moved into, and BNB Chain warns that an ECDSA admin key, upgrade path or recovery module is a back door and that funds left in ordinary accounts stay exposed.
- **Alternatives considered:** reading the level off the announcement, refused as above; moving consensus too, which nothing supports; treating the 11 December demo post as evidence of activation, refused because it predates the fork and targets a local node.
- **Decided by:** assistant, on the on-chain evidence, under the published definition of Testing ("usable on a public testnet, or in released software not yet switched on").

### D271 — Cosmos keeps Testing although Cosmos Labs now says not to enable post-quantum keys (2026-12-21)

- **Decision:** both Cosmos cells keep **Testing (released, not enabled)**, and the text carries the instruction instead. On 21 December 2026 Cosmos Labs told ledgers not to enable post-quantum keys yet, answered "no" to whether a ledger should enable them now, and said plainly not to enable ML-DSA consensus keys until a consolidated post-quantum release planned for Q1 2027.
- **Why the level does not move.** "Released, not enabled" describes exactly the state the stack is in: the ML-DSA code is in Cosmos SDK v0.55 and CometBFT v0.40, and no chain has switched it on. The vendor saying "do not switch it on" strengthens the "not enabled" half of that label; it does not make the code unreleased.
- **The case for moving it to Planned, recorded because it is arguable.** A reader may hold that software its own publisher tells you not to run is not meaningfully in testing, and that the real post-quantum release is the Q1 2027 one. This entry rests on what the label states rather than on a judgement about how usable the released code is, and the maintainer may prefer the other reading.
- **This source is a brake, and the row says so.** It is the first Cosmos source to answer the in-place migration question with a date: there is no rekeying today, which is why a user must create a new account and transfer, and rekeying arrives with the Q1 2027 release. No live chain has rotated validator keys, and now the stack's publisher has told chains not to.
- **The milestone gained a date it did not have**, Q1 2027, written `2027-03` as every other Q1 target on the site is written.
- **The author is not named.** The post carries an individual byline; the row and this entry credit Cosmos Labs, as the site does not name a private person.
- **Alternatives considered:** moving both cells to Planned, recorded above as arguable rather than taken; leaving the row untouched because no level changed, refused because the cells asserted an opt-in capability that the publisher now tells chains not to use.
- **Decided by:** assistant, under the published level definitions; the arguable alternative is flagged for the maintainer.

### D277 — Production on an accounts layer is shown by a dated count of transactions and senders (2026-12-21)

**Decision:** where a chain's indexer offers a signature-scheme filter, the
`production` level on an accounts layer is evidenced by a dated count of
post-quantum-signed transactions **and distinct senders over a named day**. A
single explorer link to a single transaction is not enough on its own.

**Why:** the level asks for use beyond the provider's own announcement, and for
that use to be real rather than one demonstration account. One transaction
cannot tell those apart; a day's spread of senders and transaction types can.
Algorand's row had rested on one explorer link for four months, and the count
that replaced it found 10,696 Falcon-signed transactions from 169 senders on 19
December 2026, across asset transfers, application calls, payments and key
registrations.

**Why distinct senders, and not a transaction total.** One busy account can
produce any number of transactions. The sender count is what separates a live
user base from a single integration, and the transaction types say whether the
use is ordinary or a narrow test.

**What this does not require.** A chain whose indexer offers no such filter is
not held to it: Sui's does not, and its row says what could not be counted
rather than claiming an absence. The rule raises what counts as proof where
proof is available; it does not turn a missing tool into a level.

**Alternatives considered:** accepting an explorer link as before, refused
because it cannot show use is real; and requiring a count on every chain,
refused because it would punish rows whose chains publish no filter.

**Decided by:** a seat's finding, accepted as a default. The count was taken
from a third-party indexer rather than the chain's own service, which is the
stronger evidence for a level that asks to go beyond the provider's word.

### D282 — Open access is itself the proof D62 asks for (2026-12-21)

**Decision:** D62's clause "or a released product anyone can use now" means what
it says, and a product anyone can download and use today meets the `production`
bar without a separate adoption count. A closed product does not: it needs a
named client or a checkable key, account or transaction on mainnet.

**Why:** D62 asks for proof beyond the provider's own announcement, and open
access *is* that proof. A reader can install the wallet and find the
post-quantum feature themselves; nothing is being taken on the vendor's word.
Fireblocks is the opposite case — enterprise sales, no public access, nothing a
reader can check — so the vendor's announcement is all there is, which is
exactly what D62 excludes. The asymmetry is correct rather than inconsistent.

**The test is the feature, not the download.** A product shipping its
post-quantum feature behind a waitlist, an invite, a beta channel, or on testnet
only does not qualify, however public its repository. Manatee is that case: an
unaudited beta against a testnet example contract.

**The proof is still a cited artifact** — release notes, a store listing, a
tagged release — and never a test of our own, which D62 already forbids.

**What this fixes.** The clause had been read as a loose exception and applied
to chains strictly and to wallets not at all, so one page held both readings at
once. On the literal reading, Zodl, Meteor Wallet, NEAR Mobile and Pera are
`production`; the custody, HSM and MPC rows are unaffected, since those products
are not open to anyone.

**Status:** reads D62, which is unchanged. D62's text was never wrong; only its
application was, so nothing there is amended. D277 is narrower and does not
reach a wallet row: it governs an accounts layer on a chain whose indexer offers
a signature-scheme filter.

**Alternatives considered:** amending D62 in place, refused because its words
were right; and splitting the rule so chains and wallets read it differently,
refused because one level would then mean two things on the site.

**Decided by:** the maintainer, who drew the distinction between a downloadable
wallet and a closed product such as Fireblocks. A review seat had graded the
three wallets `live` on the stricter reading and flagged the tension rather than
resolving it.


### D283 — Linea's published roadmap moves three cells off "none" (2026-12-21)

**Decision:** the Linea row on Rollup proofs, and both layers of the Linea row on
Blockchains, move from `none` to `planned`. The Cross-chain bridges row stays at
`none`.

**Why:** three cells asserted "no plan found" against sources published before
each was last searched — Consensys on 26 November and 10 December 2026, and Linea
itself on 17 December. The bridges row stays at `none` because none of the three
names a bridge component, which is the rule that page states.

**Why planned and not research:** [D61](#d61--research-level-2026-12-12) settles
it, not the legend's wording. Research requires "no commitment", and D61 ends "a
commitment plus a proof of concept is planned". Linea and Consensys both publish
named steps in roadmap tables, so there is a commitment.

**Why planned and not testing:** gnark can export BLS12-381 verifiers today, but
Consensys says BLS12-381 "is not post-quantum, so it is a stopgap". A released
capability that is not post-quantum earns no post-quantum level. That rule is
general and not particular to Linea.

**A classical curve swap is not a post-quantum step.** Linea's dated, funded step
moves the final proof from BN254 to BLS12-381, another classical curve; the
hash-based step that would remove the curve has "no fork or date agreed yet".
Reading the first as post-quantum progress is what a reader of the roadmap is
most likely to get wrong.

**Also changed in the same commit:** two gap sentences that encoded the old level.
Rollup proofs said "Scroll, Linea, Taiko and Succinct have published no
post-quantum plan", which was stale for Succinct too, since that row has been
`planned` since 8 December. Blockchains listed Linea under "No published
post-quantum plan at all".

**Scheme fields:** Linea's `schemes` stays empty on Blockchains, because Linea
names no scheme of its own; leanSPHINCS and leanXMSS are Consensys describing what
Ethereum is doing. Rollup proofs gains `hash-based-proofs`, which Linea does name.

**What the three cells say about our searching.** The earliest missed source is
three weeks older than the search that missed it, not three days. Three stale
cells across two categories from one project's publications is a search problem,
not three unlucky rows, and it is the argument for re-reading every `none` row at
each snapshot instead of trusting a row's own `searched` date.

**Alternatives considered:** holding at `none` until a date is published, rejected
because `planned` is "on a roadmap or in a proposal" and sets no date requirement.

**Decided by:** an assistant default, not yet ruled on by the maintainer. The
proposal was made with a request that it be checked rather than taken on trust;
the check confirmed it against LEGEND and D61 and found a third stale cell the
proposal had missed.


### D284 — The BN254 warning states a conclusion and no argument (2026-12-21)

**Decision:** no page says why BN254 fell on 6 December 2026. Rows say that the
Ethereum Foundation stated the conclusion, and nothing more. No mechanism,
result or security-level figure goes anywhere on the site unless a source we
have read publishes one.

**Why:** the advisory's body is 180 words. It states that BN254 "should now be
treated as insecure, including against classical, non-quantum attackers", tells
Tornado Cash users to withdraw calmly, and asks rollups and bridges to
"re-examine their defence in depth". It contains no cryptanalysis and no revised
estimate, and the only digit strings in it are "1" and "254". The word "bit"
does not appear.

**What this rules out:** a figure of the form "estimates had already fallen to
about 100 bits" must not appear, and nothing on the site may imply the Foundation
published one. No source has been found that supplies the argument the advisory
omits (searched 2026-12-22).

**Why record it:** three pages call BN254 the most urgent risk, and an absent
explanation invites each seat to supply one. A draft written here the same day
carried the 100-bit figure as though the Foundation had given it. An advisory
that gives a conclusion without an argument is a fact about the advisory, and
leaving the gap visible is more honest than filling it.

**Decided by:** an assistant default on a seat's reading of the advisory, carried
to the other seats the same day. Accepted by the maintainer on 2026-12-22.

**Corrected 2026-12-22:** an earlier version of this entry asked rows to point at
PQAI #2 of 8 December as the place where the reasoning sits, and attributed to
Consensys a note about CurveSmash cost estimates against pairing curves. Two
reads of that page on 2026-12-22 found it never mentions BN254, pairing curves
or CurveSmash. No published row ever carried that pointer, so no page was
wrong; the error was in this entry alone.

### D285 — The sBTC peg stays at none; its column grades the signers' keys (2026-12-21)

**Decision:** the Stacks rows correct their date to 31 March 2027 and the
Blockchains consensus cell moves from `none` to `planned`. The Bitcoin layers
`peg` cell stays at `none`, with its text rewritten.

**Why the date:** the site printed April 2027, from a Stacks post on X of 4
December. Stacks Labs' own roadmap post, updated 21 December, folds native
transaction signing into the same upgrade as block authorization and Clarity
verification, and targets 31 March 2027. **A wrong figure is worse than a missing
one, so this is a correction, not an update**, and a detail on each row records
the supersession rather than erasing the April figure. The date was printed in
four cells across two categories, which is the same multiplication the Linea
staleness showed under [D283](#d283--lineas-published-roadmap-moves-three-cells-off-none-2026-12-21).

**Why consensus moves:** the cell said "No plan; anchored to Bitcoin". Stacks
Labs is "adding post-quantum signatures to every block, alongside the
conventional signatures miners and signers use today", with both required, names
ML-DSA its primary candidate, and dates it. That is a consensus plan with a
scheme and a date, from the source the accounts cell now cites — leaving the next
cell asserting no plan from the same post would have been worse than the state
before.

**Why the peg does not move**, although Stacks now publishes more about the
reserve than before, including that "the reserve's Bitcoin public keys are
exposed": the column's own definition is "who holds the BTC that backs the layer
on Bitcoin, and that group's post-quantum plan for its keys". Stacks Labs plans
to migrate the reserve "when Bitcoin supports suitable post-quantum outputs",
which is about the output type on Bitcoin, and says post-quantum verification is
"still needed" for the signers' own approvals, naming no scheme or date for those
keys.

**The principle:** a column's stated definition decides its level, not the volume
of new material about the row. That is the same discipline keeping the Linea
bridges row at `none` under D283 while two sibling rows move.

**Decided by:** an assistant default on the instruction to correct the date; the
consensus level and the peg's hold were a seat's calls, argued from the column
definitions. Not yet accepted by the maintainer.


### D287 — Production on a consensus layer is shown by the authority keys and a run of sealed blocks (2026-12-21)

**Decision:** on a consensus layer, `production` is shown by two things read
together: the chain's authority or validator keys readable in mainnet storage as
post-quantum keys, and a sustained run of blocks carrying post-quantum seals.
Neither alone is enough.

The authority set answers "whose keys", the run of blocks answers "in use". A
single sealed block is a demonstration; keys held by a minority of authorities
leave the chain producing blocks classically.

D277 gives the accounts layer its own standard, a dated count of transactions and
distinct senders, and says so. Nothing equivalent covered consensus, so the
question turned on whichever reader looked at it. Three readers stopped at the
same cell before this was written.

Both facts are read from the chain, which D133 permits as a source with the
chain, the storage item, the block height, the endpoint and the read date.

**Why:** a consensus layer has no transactions of its own to count, so D277's
test cannot be carried across. What it has instead is a fixed set of signers and
an unbroken sequence of blocks, and both are readable.

**Alternatives considered:** requiring an independent third party to confirm the
read, rejected because no such party publishes authority-key schemes; and
counting blocks alone, rejected because it does not show how many signers moved.

**Decided by:** the maintainer, on a seat's finding, asked and answered the same
day.

### D288 — Bittensor's consensus layer moves to production (2026-12-21)

**Decision:** the Bittensor consensus cell moves from `live` to `production`, and
the chain read it rests on is recorded as two references.

The cell asserted "Read from the chain on 19 Dec 2026, not from the
announcement", while none of its three references was a chain read: two were the
project's own code and one its announcement, which is the `live` definition. The
read was real and recorded in [D268](#d268--a-chains-level-is-read-from-the-chain-not-from-its-announcement-2026-12-21), but it had never been written down as a
source, so the cell's own bibliography contradicted its text.

Recorded as CH-1052 (20 authorities, each a scheme-2 entry with a 1312-byte key,
the ML-DSA-44 public-key length, at finalized head 9,774,014) and CH-1053 (seal
payloads of 2,421 bytes from block 9,745,229 against 64 bytes before it, 31
blocks sampled to 9,774,000, specVersion 508 on both sides). Read 21 December
2026 and reproduced that day.

Three reference corrections went with it. CH-1019, Bittensor's own guide,
publishes the ML-DSA-44 attribution and was cited on the accounts and old-keys
cells but not on the consensus cell, the one place the site asserts it. CH-1016
is about ML-DSA-65 account binding, not consensus, and leaves the cell. CH-1017
called release tag v500 "the release that carries the post-quantum consensus
work", but v500 is a prerelease and mainnet ran 502 on 11 December and 508 across
the cutover, so its title was corrected.

**Why:** the level was held down by a missing citation rather than by the
evidence. [D287](#d287--production-on-a-consensus-layer-is-shown-by-the-authority-keys-and-a-run-of-sealed-blocks-2026-12-21) states what the layer requires and this row meets it; the legend's
`live` reads "no real use found yet", a claim about our own searching that had
become false.

**Alternatives considered:** fixing the sourcing and holding the level, and
dropping the chain-read sentence so the cell claimed only what its published
sources carry. Both were offered to the maintainer, who chose to record the read.

**Status:** this does not supersede [D268](#d268--a-chains-level-is-read-from-the-chain-not-from-its-announcement-2026-12-21), which argued only why the cell left
`none` and does not mention `production`.

**Decided by:** the maintainer, on a seat's finding.


### D289 — A chain read that carries a level is a reference, not a commit message (2026-12-21)

**Decision:** where a cell's level or text rests on a read of the chain, that read
is recorded as a reference in the category's reference file, in [D133](#d133--on-chain-reads-as-sources-2026-12-14)'s form: the
chain, the storage item or address, the block height, the endpoint, and the day
it was read. A read recorded only in a commit message or a decision entry does
not satisfy it.

A cell may not say it was read from the chain unless such a reference is among
its own refs.

**Why:** Bittensor's consensus cell said "Read from the chain on 19 Dec 2026, not
from the announcement" while citing a merged pull request about ML-DSA-65 account
binding, a prerelease tag for a runtime mainnet never ran, and a post on X. The
read was real and [D268](#d268--a-chains-level-is-read-from-the-chain-not-from-its-announcement-2026-12-21) records it in detail, but a reader following the cell's
references arrives at the provider's own announcement and concludes the sentence
is false.

Three cold readers stopped at that cell, and one gave it as the reason they
stopped trusting the level system. The accounts layer of the same row cites three
such reads correctly, so the convention existed and one cell missed it.

**What it also fixed:** the level. On the cited record the cell could only be
`live`, whose legend reads "no real use found yet" — a claim about our own
searching. With the read cited, [D62](#d62--in-production-versus-live-announced-2026-12-12)'s checkable post-quantum key on mainnet is met.
See [D288](#d288--bittensors-consensus-layer-moves-to-production-2026-12-21).

**Alternatives considered:** treating a decision entry as the citation, refused
because the decision log is not served to readers.

**Decided by:** a seat's finding, accepted by the maintainer with the level move.


### D327 — Zcash accounts move to in production on a community measurement (2026-12-22)

**Decision:** the Zcash accounts layer moves from `live` to `production`, on a
measurement posted to the Zcash Community Forum on 19 December 2026 rather than
on anything Electric Coin Company or the Zcash Foundation published.

The measurement pulled every version 7 transaction from Mainnet since NU8's
activation height and reported 325 non-coinbase ones through block 3,691,238, of
which 121 spend post-quantum inputs and 288 create post-quantum outputs.

**What the row now says about the source**, because the strength of the evidence
is part of the claim:

- it is a community member's own scan of the chain, not a provider publication;
- the thread says its chart's ML-DSA bars are the author's own estimates;
- the transaction counts can be rechecked by anyone who reads the chain, and the
  per-input size it reports reconciles with ZIP 274's published sizes.

**Why that is enough.** [D62](#d62--in-production-versus-live-announced-2026-12-12)
asks for proof of use beyond the provider's own announcement, which is exactly
what a third party counting transactions on the public chain is. A forum post is
weak as authority and strong as a pointer: the numbers it gives are reproducible
from the chain, so a reader does not have to trust the poster. The clause it
replaces — "no Bonsai-signed or version 7 transaction has been found on Mainnet
yet (searched 2026-12-17)" — was an absence claim, and an absence claim falls to
one checkable find.

**The precedent, stated narrowly:** a measurement anyone can reproduce from
public chain data may carry a level, whoever published it, while an unverifiable
assertion on the same forum may not. What is cited is the measurement, never the
person, who is a private individual and is not named on the site.

**Alternatives considered:** `partly-live`, rejected because transparent
addresses are a whole layer of the published scheme rather than a limited or
experimental corner of it; waiting for an Electric Coin Company or Zcash
Foundation count, rejected because it would leave a false absence clause on the
site for as long as the provider stays silent.

**Decided by:** the maintainer.


### D338 — An upstream roadmap is not a chain's own plan, ruled once for every OP Stack row (2026-12-23)

**Decision:** Where a chain inherits a post-quantum roadmap from the stack it is built on, and has published
nothing adopting it, both layers stay `none` and the cell says three things: that the upstream roadmap
exists, what it covers, and that this chain has published nothing adopting it. Applied together to Ink,
Unichain, World Chain and Ronin.

**`not covered` is not the level for this**, though
[D333](#d333--a-plan-that-excludes-the-layer-is-not-covered-not-no-plan-2026-12-23) was offered for it. That
level is for a published plan that *excludes* the layer, and OP Labs' December 2026 post excludes nothing —
it covers sequencer block signing, batch submission and native post-quantum accounts, and says the changes
reach chain operators "through standard OP Stack upgrades". So these rows do not face a plan that leaves
their keys out; they face a plan that covers their keys and that they have never mentioned. `none` is what
that is.

**Fraxtal's consensus cell stays `not covered`**, on different evidence: Frax has its own published plan and
it names the accounts, the upgrade multisig and the DVN attestations rather than the keys that post blocks.
That is the distinction the level was defined to carry, and the two cases sitting side by side is how a
reader can see it.

**What the rows now cite.** Ink, Unichain and World Chain cited the January 2026 post and its January 2036
date, which the December post supersedes. All three now cite the December post for the 2027 protocol target,
the 2029 wallet-migration target and leanSPHINCS. Ronin cited the January post with no date of its own and
now cites the December one too.

**A note about the two sources, because they are easy to confuse.** `CH-0085` and `CH-0903` are **distinct
pages at distinct paths**, not two versions of one page, and three readers conflated them on 2026-12-23 in
three different ways: one checked the January URL, found January 2036, and concluded the December post did
not exist; one carried January's "participating OP Stack chains" qualifier onto the December post, which
does not contain it; and only reading both settled it. Upstream's own scope widened between them, from a
hardfork across OP Mainnet and participating chains to changes arriving through standard OP Stack upgrades.

**Alternatives considered:** `planned` on the strength of the upstream roadmap, rejected because it would
credit a chain with a commitment it has not made and would make the column say the same thing about a chain
that has published a plan and one that has published nothing; `not covered`, rejected above; leaving the
superseded citations in place and only re-dating the searches, rejected because the rows would keep telling
readers January 2036 when upstream now says 2027.

**Decided by:** the maintainer, applied to all four rows at once at the maintainer's request rather than
row by row.

### D448 — A chain that adopts its stack's roadmap in its own words takes that roadmap's level (2026-12-28)

**Decision:** Where a chain built on a shared stack states, on a channel it controls, that it will adopt or upgrade alongside its stack's post-quantum roadmap, its layers take the level that roadmap holds on the stack's own row. The milestone says the chain follows the upstream date, and gives no date of its own unless the chain published one. First applied to Robinhood Chain, whose accounts and consensus move from `none` to `planned` on Arbitrum's roadmap.

**Why:** [D338](#d338--an-upstream-roadmap-is-not-a-chains-own-plan-ruled-once-for-every-op-stack-row-2026-12-23) keeps an upstream roadmap out of a chain's row only while the chain "has published nothing adopting it". Its test is adoption, so a chain that adopts the roadmap passes it. Keeping such a row at `none` would make the column say the same thing about a chain that has committed to a plan and one that has said nothing.

**The evidence for Robinhood Chain, read on 28 December 2026:**

- On 22 December 2026 Robinhood Crypto's own X account published an article saying Robinhood "will launch the Robinhood Chain upgrade alongside Arbitrum's" and that the chain "will upgrade alongside" Ethereum and Arbitrum (CH-1246). Robinhood's 2024 newsroom recap names that account as one of its own, so under [D330](#d330--a-company-channel-is-the-organisation-speaking-a-personal-account-needs-corroboration-2026-12-23) it is the company speaking. Its newsroom and documentation carry no post-quantum page, and the row says the source is an X article.
- Offchain Labs' roadmap of 17 December 2026 covers both layers: a post-quantum key for accounts through native account abstraction, and post-quantum data availability and proofs for rollups (RP-0052). Arbitrum's own row holds `planned` on both.

**What the level does not claim:** a scheme or a date of Robinhood's own. Offchain aims to finish its work in 2027, and each chain's governance decides when to deploy, so the milestone gives the upstream target and no date field.

**What moved with it:** the fixture in `tests/test_new_rows.py` that pinned Robinhood Chain at `none` now pins `planned`, under [D26](#d26--test-edits-counts-and-fixtures-need-no-question-2026-12-11); no assertion was weakened.

**Alternatives considered:** keeping `none` and only re-wording, on the view that "alongside Arbitrum" names no step of the chain's own. Refused, because D338's test is adoption and this is adoption.

**Decided by:** the maintainer, on 28 December 2026, choosing the recommended option.

### D460 — A repost or quote by an organisation's main official account corroborates a personal post; the Internet Computer's consensus moves to Planned and its TLS transport to Partly live (2026-12-29)

**Decision:** a repost or a quote of a personal account's post by the organisation's **main official account** corroborates it, in the maintainer's words: "Planned if reposted by the main official account." This supersedes, for that one account, the clause of [D330](#d330--a-company-channel-is-the-organisation-speaking-a-personal-account-needs-corroboration-2026-12-23) that a repost, a quote or a like does not corroborate whoever owns the account.

- Every other account still does not corroborate: an ecosystem, secondary or regional account, an employee's account, or a handle the project merely points to. D330's "designation is not control" stands.
- A like corroborates nothing, from any account.

**Applied to the Internet Computer** (Blockchains):

- **Consensus moves from `none` to `planned`.** DFINITY's founder wrote on 18 December 2026 that the governance and subnet keys will be replaced by a double signature, a post-quantum threshold scheme combined with the classical one (CH-1088). DFINITY's main account, @dfinity, quote-posted it the same day as the explanation of its plans (CH-1250). The cell says the plan is the founder's, carried by DFINITY's own account, and that no scheme, date or NNS proposal is published.
- **TLS transport moves from `live` to `partly-live`.** NNS proposal 145687 elected a release that turns on rustls' prefer-post-quantum feature, and proposal 145697 deployed it to one subnet, io67a, both executed on 14 December 2026 (CH-1252, CH-1253). The dashboard's subnet list, read on 28 December, shows the other 40 of 41 subnets on another release (CH-1450).
- `live` rested on a merged change that makes the hybrid group the default for every node, and no elected release carries it (CH-1081). So the changelog records the transport move as a fix; the consensus move follows the rule change.
- Accounts stay `none`.

**Why:** when the organisation's own main account shares a plan as its explanation, the organisation is speaking through that post; secondary, ecosystem or employee accounts still cannot speak for it. (The maintainer, 2026-12-29, in interview.)

**What else this reaches:** the rows judged under D330 were re-checked on 29 December 2026 for a repost or quote by the main official account (Aptos, Arweave). None was found in what could be read, which was each post's own page and the account's latest posts, since X's own search was not available. So no other level moves; a move found later is proposed to the maintainer, never applied by a seat.

**Alternatives considered:** an exception for this row alone, with D330 unchanged; keeping consensus at `none`; keeping transport `live` on the grounds that a canary subnet on mainnet is a release in use.

**Decided by:** the maintainer, on 2026-12-28 (both levels, plan #79 D43) and 2026-12-29 (the rule), in interview.

### D450 — BitGo's keys and transport move to Planned, and Upbit's transport to Live, on their December statements; a move to fresh addresses moves no level (2026-12-28)

**Decision:** BitGo's Keys move from `research` to `planned` and its TLS transport from `none` to `planned`, on its press release of 21 December 2026 (CU-0177). Its chain support stays `research`. Upbit's TLS transport moves from `none` to `live`, on its notice and report of 16 December 2026 (EX-0041, EX-0043). MEXC's Keys stay `none` (EX-0042), and Binance's transport stays `planned` (EX-0040). Decided by the maintainer.

**Why:**

- BitGo says it has implemented multiparty signing for lattice-based and hash-based post-quantum schemes and targets production readiness in its HSMs and SDK by Q2 2027. That is a commitment with a date beside its May 2026 simulation, and the About page rates a cell with both a commitment and a proof of concept as planned.
- BitGo says that in 2027 it plans to begin moving the cryptography it uses for encryption, authentication and secure communications to post-quantum cryptography. That names a component and a year, as Fireblocks Trust Company's planned transport cell does. It names no chain or date for post-quantum transactions, so chain support stays `research`.
- Upbit's report says it has finished applying a hybrid key exchange to its TLS 1.3 connections, pairing the existing key exchange with a post-quantum key-encapsulation mechanism; it names no scheme. A provider's own statement that it is in place is live (announced), as for Anchorage's internal TLS; no handshake of ours counts.
- The report's link was taken from Upbit's own notice on upbit.com, and the file is served from its operator Dunamu's domain over HTTPS. Its title matches the notice, and it was checked for active content and malware before it was read. It was not stored.
- MEXC dates the first phase of a cold-wallet "security migration" to the end of Q1 2027, but does not say what it changes and is still evaluating signature algorithms. That is not a post-quantum commitment, so the cell stays `none` and its text says what the plan leaves out.
- Binance says about 80% of its planned upgrades were done on 17 December, but the figure mixes connections and key management and does not say which connections negotiate the new key exchange. Its transport stays `planned` until it does.
- Binance's roadmap of 17 December names ML-KEM and ML-DSA for the upgrades due by 31 January 2027, so its row now lists both as planned schemes: ML-KEM for its hybrid TLS key exchange, ML-DSA with its purpose not stated (EX-0040).

**What does not move a level:** a company moving bitcoin to fresh addresses whose public keys are unexposed. Binance, Coinbase, Upbit, Bitget, BitGo, Robinhood and Gemini say they did or will, and the rows now say so with dates and say it is not post-quantum cryptography. Binance itself calls it "a mitigation, not a substitute for post-quantum signatures".

Amounts counted by third parties stay off the site, and an executive's statement in an interview or on a personal account is a lead, not the company's statement.

**What moved with it:** the fixture in `tests/test_provider_rows_71.py` that pinned the references of the Exchanges gap on exposed wallet keys now pins the seven companies the sentence names, under [D26](#d26--test-edits-counts-and-fixtures-need-no-question-2026-12-11); no assertion was weakened.

### D335 — Five consensus cells settled: three move, and two are rewritten without moving (2026-12-23)

**Decision:** On Chains, the consensus layer moves for three rows and is rewritten at the same level for
two.

- **Avalanche to `planned`.** ACP-312, a draft opened on the Avalanche Foundation's own repository on
  22 December 2026 with status Proposed, would allow ML-DSA-44, ML-DSA-65 and ML-DSA-87 staking key
  types. Its own abstract says that staking key "also signs the node's IPs and the blocks it proposes",
  so it reaches consensus and not only peer authentication. It carries no activation date, states that
  no reference implementation exists, and leaves BLS and secp256k1 to future ACPs.
- **SKALE to `planned`.** SKALE's manifesto of 7 December 2026 puts post-quantum consensus, a
  post-quantum bridge and a post-quantum committee key in phase 4, timed "Q4 2027 – Q1 2028" and
  addressed to "Validators and the protocol". No scheme is named for any of the three.
- **Cellframe to `live`.** The row said the validators' signature scheme is not published. It is: the
  manual tells a Backbone master node to create its block-signing certificate with `sig_dil`, and says
  "It is recommended to use the CRYSTALS-Dilithium signature".
- **Aptos stays `none`** and **the Internet Computer stays `none`**, both rewritten to say what was
  published and why it is not the organisation speaking, under
  [D330](#d330--a-company-channel-is-the-organisation-speaking-a-personal-account-needs-corroboration-2026-12-23).

**Why Cellframe is `live` and not higher.** `partly-live` asks for real use, and nobody has established
which schemes live Backbone blocks actually carry: the explorer is a script-driven application and its
interface was not reverse-engineered. `live` is the legend's own wording for available by the provider's
statement or code with no real use found. The cell says so, so a later seat who reads the chain knows
exactly what would move it.

**The caveats the Cellframe cell keeps**, because `none` to `live` is a four-band move: the scheme is
recommended and not enforced, the Backbone chain configuration pins no signature type, and the node's own
type list still holds classical ECDSA beside Dilithium, Falcon and SPHINCS+. The last matters most — a
reader could otherwise take `live` to mean the classical option is gone.

**Two media claims stay out of these rows.** An "XLS-295" said to add ML-DSA-44 across XRP Ledger
validator manifests does not exist; XRPLF numbering reaches XLS-0103. And the Falcon-then-SLH-DSA
ordering an outlet attached to Aptos appears nowhere in the article it was reporting, which names
categories of cryptography and no scheme at all.

**Two citations were replaced by the primary source.** The Aptos row and the Gaps bullet both described
the CTO's article through a publication's report of it; both now cite the article. A row that cites an
outlet's account of a source anyone can read is the weaker citation in every case.

**One source correction carried into a row:** the Cellframe manual page shows no publication or updated
date of its own, so its reference gives the access date alone and states that the page is undated, rather
than the front-matter date a research note reported.

**Alternatives considered:** `partly-live` for Cellframe, rejected above; `planned` for Aptos and the
Internet Computer, rejected under D330; leaving Avalanche at `none` because ACP-312 is only a draft,
rejected because `planned` is the level for a proposal and the row says the proposal's own status.

**Decided by:** an assistant default that the maintainer accepted, with the Cellframe level and the Aptos
reading settled by the maintainer after this seat raised them.

### D333 — A plan that excludes the layer is "not covered", not "no plan" (2026-12-23)

**Decision:** Where a project has published a post-quantum plan and that plan leaves out the layer a row
is rating, the cell is `not covered`, not `none`. The cell's text must say that a plan exists, that this
layer sits outside it, and point at the plan, so a reader can see why rather than only that.

**Applied today to three consensus cells**, the first use of this level anywhere on the site:

- **QANplatform.** It "concluded the consensus-client decision" by selecting Lighthouse, and then chose a
  design working "entirely within XLINK, with only minimal patches to the execution client" rather than
  porting its post-quantum logic into that client. Its MainNet genesis binds each validator to a BLS key,
  which is classical and pairing-based.
- **Mantle.** Its plan stages the multisig that controls contract upgrades and names no key that posts
  blocks.
- **Fraxtal.** Frax's plan names the accounts, the upgrade multisig and the DVN attestations, and not the
  sequencer or batcher keys.

**Why this is not a level that moves anything:** `not covered` sits in the `no plan` band beside `none` and
`n/a`, and in the set the Gaps page counts as a consensus layer behind its accounts layer. So the bands, the
colours and every published figure stay exactly as they were, and the only new thing on the page is a
"Not covered" segment of three in the table's overview. What changes is what the cell says, and that is
the point: "a plan exists and excludes this layer" is a different fact from "no plan was found", and
until today the site had nowhere to put it.

**Why the rows were wrong before, and not merely out of date:** each said no plan was found on a date after
the plan had been published. That is the same error as the four rows
[D331](#d331--an-absence-check-reads-the-projects-own-blog-and-its-own-x-account-before-it-reports-nothing-2026-12-23)
covers, but with the opposite cause: there a plan was missed, here a plan was read and its exclusion was
recorded as an absence.

**This governs more rows than these three.** Several OP Stack chains inherit an upstream roadmap that does
not cover their own keys, and the question arises for each of them. Those rows are deliberately left for a
later change rather than swept in with this one.

**Alternatives considered:** `planned`, rejected because none of the three has a plan for the layer in
question; keeping `none`, rejected because it says the project published nothing, which is false, and a
reader comparing a chain that has published nothing with one whose plan stops short learns nothing from an
identical cell.

**Decided by:** the maintainer, on a seat's reading of QANplatform's own milestone posts.

### D332 — Six account levels move, and each row says what the level rests on (2026-12-23)

**Decision:** On Chains, the accounts layer moves for six rows, and the consensus layer moves with it where
one source covers both.

- **Hyperliquid to `testing`** (`where: testnet`). A reference client in Hyperliquid's own GitHub
  organisation sets, uses and clears an SLH-DSA-SHA2-128s key beside an address's ECDSA key on the
  testnet; mainnet is unchanged.
- **Filecoin to `planned` on both layers.** Filecoin published a dated commitment on 11 December 2026 to
  be fully quantum safe by the end of 2027, with accounts in phase 1 and consensus in phases 1 and 2.
- **Pharos to `research` on both layers.** Pharos reports a proof of concept that passed internal
  validation in November 2026; the post-quantum devnet is "in progress" and has not launched, so nothing
  is usable and `testing` would overstate it.
- **Mantle to `research`.** Mantle reports internal proofs of concept for two account-abstraction
  directions and onchain verification tests on its Sepolia testnet, and commits to neither.
- **Fraxtal to `planned`.** Frax committed to adopting EIP-8141 and its companions "as soon as they're
  ready", which is a commitment with no date rather than work in progress.
- **XDC to `research`.** XDC says seven signature approaches are live on eight devnets, ML-DSA-44 for
  wallets among them. No devnet endpoint or transaction was confirmed, and XinFin's own post-quantum
  branch states that wallet and transaction signatures are out of its scope, so the claim is the
  project's and the evidence is not.

**Why each row says what its level rests on:** these six levels rest on different kinds of evidence — code
in the project's own organisation, a dated commitment, an internally validated prototype, and a claim
nobody outside the project has checked. A reader comparing two rows at the same level needs to see which
is which, so each cell names its evidence rather than only its conclusion.

**Where the level is lower than the project's own words:** the row says so and says why, as the XDC row
does. The site does not contradict a project; it reports what the project published and what could be
confirmed.

**Alternatives considered:** `testing` for Pharos and XDC, rejected because no network anyone outside the
project can reach has been shown to exist; `planned` for Mantle, rejected because its own article says the
direction is not chosen; `none` for XDC, rejected because the project's own account made a specific,
dated, scheme-naming claim, and recording nothing would hide it.

**Decided by:** an assistant default that the maintainer accepted, with the XDC level left to this seat's
judgement.

### D328 — Sei consensus moves to planned, and the row says the code lags the specification (2026-12-22)

**Decision:** the Sei consensus layer moves from `none` to `planned`, and the
cell states in its own text that the implementation lags the specification.

SIP-5 was rewritten on 16 December 2026 and set to Final on 22 December 2026,
retitled "Post-Quantum Authorization for EVM Accounts and Validators". It
specifies an `ml_dsa_44` consensus key type with no dual-signature envelope and
no fallback, a rotation message that preserves operator identity, delegations and
voting power, and a governance height after which classical consensus signing
ends.

**Why `planned` and not `testing`:** validator key generation on both `main` and
`release/v6.9` still refuses every key type but Ed25519, so there is nothing a
validator can run. A Final specification with no code is a plan, which is what
`planned` means.

**Why the cell says so out loud.** "Planned" misleads in both directions here
without the sentence: a reader who knows the specification is Final reads the
level as too low, and a reader who does not reads it as work already under way.
The row also keeps its code citation that Sei validators sign with Ed25519 today.

**One trap recorded so the next seat does not fall into it:** SIP-5 specifies
ML-DSA-44. Upstream CometBFT work has been reported at ML-DSA-65. They are
different parameter sets and the row must not blur them
([D294](#d294--a-family-is-not-a-parameter-set-and-a-certificate-is-not-a-product-2026-12-22)).

**Alternatives considered:** `testing`, rejected for want of any code a validator
could run; leaving `none`, rejected because the cell's "No post-quantum plan for
consensus found" was false from 16 December.

**Decided by:** the maintainer.

### D343 — World Chain is the first `partly-live` transport cell, and it is the optionality that limits it (2026-12-23)

**Decision:** World Chain's TLS transport cell is written at `partly-live`, citing `CH-1092`, `CH-1093` and
`CH-1094`. It is the fifth cell in the column [D334](#d334--blockchains-gets-a-tls-transport-column-written-only-where-a-chain-has-published-something-2026-12-23)
created, the first below `live`, and the first where a chain's post-quantum transport is optional rather
than on by default.

**What World Chain published:** `docs/signer-integration.md` says "The signer connection uses the AWS-LC
provider with TLS 1.3 and mutual certificate authentication. It prefers X25519MLKEM768 when supported by
the peer and permits classical key exchange." The release notes for v2.12.0-rc.1 say the same at release
level. The connection is the node's link to its remote KMS TEE signer, and the document targets that signer
"for both transports", so the preference is not confined to the opt-in binary transport.

**Why `partly-live` and not `live`: remote signing is itself optional.** "Local signing retains the existing
flags", and a builder "requires an explicit local key or remote configuration" — so a node configured to
sign locally opens no such connection and gets none of this. That is a deployment the project's own
documentation describes as limited, which is D334's test for `partly live`, and it is materially weaker
than a dependency default that puts the hybrid group first for every node.

**No part of the level rests on the hybrid-ness, and no later seat may make it.** "Permits classical key
exchange" is what every hybrid group does, and on this site hybrid earns full marks:
[D163](#d163--provider-pages-keys-chain-support-and-tls-transport-2026-12-15) has given hybrid transport
`live` on six provider pages since 15 December, and the three cells that landed earlier today are all
`live` on exactly that evidence. Reading the classical fallback as partial here would quietly contradict
four existing cells. The optionality is the whole of the reason.

**The cell says what it does not protect.** The link carries Flashblock authorization and publication
signing on Ed25519 and PBH transaction signing: the recorded traffic is protected and the signatures
travelling over it are not. A reader meeting a transport badge on a row whose accounts and consensus are
both `none` has to be able to see that nothing about the keys changed, so the cell says so in terms.

**Whose the preference is, the source does not say.** The document names the AWS-LC provider but never says
whether the group order is that provider's default or World Chain's own configuration, so the cell names the
provider and claims no authorship.
[D296](#d296--a-product-gets-the-level-for-protection-its-users-actually-get-and-the-cell-says-whose-it-is-2026-12-22)
asks for whose the protection is, and here the honest answer is that it is not established.

**This restores a claim, and the removal that preceded it was right.** The same fact had stood in the
consensus cell as "a post-quantum key exchange on the connection to its signer", resting on a README line
about the OP Stack that does not mention it, and a seat removed it this morning for that reason. An
unsourced true claim is indistinguishable from an unsourced false one until somebody opens the reference,
so the removal was correct on the evidence then available. It returns in a better column with the two
documents that state it.

**A published figure moves.** `transport_shipped` on the Gaps page counts `production`, `live` and
`partly-live`, so it goes from three to four, verified on the built page rather than predicted. The
Blockchains chart's transport bar goes from four rows to five and now draws a `Partly live` band, which the
legend already keys. No other figure moves: `transport` is in `SECONDARY_LAYERS`, so the home page's
most-advanced-level count skips it, and accounts and consensus are untouched at `none`.

**Alternatives considered:** `live`, rejected because a default World Chain deployment may have no
post-quantum transport at all; leaving the cell out, rejected because the column exists to be filled where
a chain has published something and World Chain has; and putting the fact back in the consensus cell, rejected
because a key exchange protects a connection and not a consensus key, which is D334's reason for the column.

**Decided by:** the maintainer's ruling behind D334, applied by an assistant; the orchestrator confirmed
that filling a cell in an existing optional column is not a scope change needing a fresh question.

### D346 — A chain's own consensus drafts go in the cell even when every one of them is classical (2026-12-23)

**Decision:** World Chain's consensus cell names its own two drafts — WIP-1005 and WIP-1008 — and says in
the same sentence that neither is post-quantum. The level stays `none`.

**Why:** a cell that reports only what an upstream roadmap covers reads as though the chain is doing nothing
about consensus, when World Chain is actively designing it and has not chosen post-quantum. The absence of a
post-quantum plan is a different fact from the absence of a plan, and the row could not tell them apart.

**This is the complement of [D338](#d338--an-upstream-roadmap-is-not-a-chains-own-plan-ruled-once-for-every-op-stack-row-2026-12-23), not an exception to it.**
D338 keeps an upstream roadmap out of a chain's row. This keeps the chain's own drafts in. Read together:
the row records what the project itself published, whether or not it is post-quantum, and does not record
what its upstream published on its behalf.

**The risk the maintainer accepted, and how the wording handles it.** Naming consensus design activity next
to a `none` badge can read as progress toward something it is no progress toward. So the sentence leads with
"none of that design is post-quantum", says both are drafts of World Chain's own, says both are classical,
and ends on a checkable fact rather than a judgement: **neither document contains the word quantum.** That
was measured — zero occurrences in each — not inferred from reading them.

**What the two drafts are:** WIP-1005 (Draft, 20 May 2026) records that the chain runs a permissioned
Cannon-based fault-proof system, `game-type=1`, with `op-proposer` posting output roots every 20 minutes, and
evaluates ZKP and TEE replacements. WIP-1008 (Draft, 13 Jul 2026) would add a WLD-staked validator overlay
whose validators sign BLS attestations over the unsafe chain. BLS is pairing-based and classical, so the
overlay would add a signature a quantum computer forges, not one it cannot.

**Alternatives considered:** leaving them out, which the orchestrator recommended and the maintainer
overruled, on the ground above; and putting them in the details rather than the cell, rejected because a
reader who stops at the cell is exactly the reader who would misread `none` as inactivity.

**Decided by:** the maintainer, against the orchestrator's recommendation.

### D349 — A deferral to an undecided upstream is not a plan (2026-12-23)

**Decision:** a chain that commits to adopt a **named** upstream mechanism has a plan and may reach
`planned`. A chain that commits to adopt whatever another chain eventually decides has a **dependency**, not
a plan, and stays at `none` while the upstream is undecided.

**Why:** [D56](#d56--how-levels-are-assigned-2026-12-11) puts `none` at "intent with no
scheme, component or date". A promise to follow an undecided upstream names none of the three, because there
is nothing yet to name. Reading it as `planned` would grade a chain on another project's future decision.

**The two rows the rule separates, both re-searched the same day:**

- **Fraxtal** is `planned`: Frax's article of 7 Dec 2026 commits to adopting [[std:eip-8141]] and its
  companion EIPs, a mechanism that exists and is named.
- **Litecoin** stays `none`: its plan of 21 Dec 2026 says Litecoin "will follow Bitcoin's lead" and will
  adopt whatever "gains consensus on the Bitcoin network", naming Waystone and Tripwire only as examples of
  proposals it would follow. Bitcoin has settled on neither.

**Alternatives considered:** treating any published commitment as `planned`, rejected because it would put a
chain at `planned` on a document that names nothing a reader could check; and a new level between `none` and
`planned`, rejected as a tenth level for one distinction the cell text can carry in a clause.

**Decided by:** the maintainer, on the Litecoin case, on 2026-12-23.

**The rule's test is whether the mechanism is named, not whether it is final — settled within the hour, on
Cronos.** The re-search that produced this entry also found Cronos's newsletter of 25 Nov 2026 committing to
adopt EIP-8141 "as it's finalised", and the seat kept Cronos's accounts at `none` while **Fraxtal sat at
`planned` on near-identical words**: "We will adopt EIP-8141 and its companion EIPs … as soon as they're
ready". Same EIP, same conditional, no date and no scheme of their own in either. The site was grading one
body of evidence two ways on two rows.

So the conditional is not what decides it. **Cronos's accounts moved to `planned`** ([D351](#d351--cronoss-accounts-move-to-planned-on-cronoss-own-evidence-2026-12-23)),
Fraxtal was not touched, and Litecoin stays `none` because it names no mechanism at all rather than because
its adoption is conditional. A rule whose first application exposed an inconsistency on an untouched row is
a rule worth having written down.

**Decided by:** the maintainer, on 2026-12-23, on the Cronos/Fraxtal reconciliation.

### D350 — Litecoin's accounts stay `none`, and the gaps say what its plan is (2026-12-23)

**Decision:** Litecoin's accounts cell stays at `none` after the plan of 21 Dec 2026, and both gap sentences
that called Litecoin planless are reworded to say that a plan exists and names no scheme or date.

**Why:** the accounts layer asks whether account signatures are moving to post-quantum, and neither half of
the plan moves them. Ordinary spends defer to Bitcoin, which [D349](#d349--a-deferral-to-an-undecided-upstream-is-not-a-plan-2026-12-23)
settles. The MWEB half is a **supply-integrity fallback, not a migration**: because the maths that hides
MWEB amounts also proves no coins were created from nothing, a secp256k1 break would allow undetected
counterfeiting, and exit-only mode answers that by letting coins leave MWEB to ordinary addresses with
amounts revealed — still signed with ECDSA. Switch commitments predate the plan and cover coins already
there.

**The level stayed, so the prose had to move.** "No published post-quantum plan at all: Litecoin …" on the
Blockchains page and "Litecoin has published no post-quantum plan" on the Custody page both became false on
21 December while the level stayed right. A level that does not move is not evidence that the prose around
it still holds.

**The search date was not left stale.** A re-search that disproves an absence must not re-date the absence,
but the cell no longer asserts one: it states the plan and what the plan omits, and 2026-12-23 dates that
claim truthfully. The validator requires a `none` cell to end with a search date, so leaving it off was not
available either.

**Alternatives considered:** `planned`, recommended first by the seat that found the plan and withdrawn by
it after reading [D56](#d56--how-levels-are-assigned-2026-12-11) and [D74](#d74--a-component-must-be-named-more-narrowly-than-the-product-2026-12-11); and `research`, rejected because the plan is neither a proof of concept nor a
benchmark.

**Decided by:** the maintainer, on 2026-12-23.

### D351 — Cronos's accounts move to `planned`, on Cronos's own evidence (2026-12-23)

**Decision:** the Cronos accounts layer moves from `none` to `planned`. The cell says that the plan is to
adopt Ethereum's mechanism rather than a scheme of Cronos's own, and that it carries no date. The consensus
layer is unchanged, and Fraxtal is unchanged.

**Why:** Cronos Labs' newsletter of 25 Nov 2026 says accounts are a separate track that follows Ethereum,
and commits to adopting [[std:eip-8141]] frame transactions as the EIP is finalised. Fraxtal already sat at
`planned` on near-identical words about the same EIP, so leaving Cronos at `none` graded one body of
evidence two ways on two rows.

**What the new rule actually tests**, settled here:
[D349](#d349--a-deferral-to-an-undecided-upstream-is-not-a-plan-2026-12-23) asks whether the upstream
**mechanism is named**, not whether it is final. Cronos and Fraxtal both name EIP-8141. Litecoin names no
mechanism at all — "Waystone, Tripwire, or any other proposal" — so it stays `none` under the same rule.

**What the cell must keep saying:** that the commitment is to Ethereum's mechanism and not to one of
Cronos's own, and that no date is given. A reader who takes `planned` to mean Cronos is building a scheme
would be misled, and the clause is what makes the level honest.

**Alternatives considered:** moving Fraxtal down to `none` instead, rejected because a commitment to a
published, named EIP is exactly what [D56](#d56--how-levels-are-assigned-2026-12-11) calls a concrete
element; and leaving both as they were, rejected because the inconsistency was the finding.

**Decided by:** the maintainer, on 2026-12-23, within the hour of D349 being written.

### D352 — The Testing `where` vocabulary stays at three values, and edgenet is why (2026-12-23)

- **Decision:** `TESTING_WHERE` keeps its three values — `testnet`, `devnet`, `released-off`. No fourth value is added for a one-off public test cluster, and Solana's Accounts cell stays `planned`. [D246](#d246--solana-stays-planned-after-edgenet-and-the-tag-is-the-reason-2026-12-18) and [D251](#d251--avalanche-accounts-move-to-testing-after-quill-and-a-searched-absence-claim-is-withdrawn-2026-12-18) are confirmed as written.
- **Why:** D246 had already decided this on 18 December, by the same reasoning, and named three triggers that would move the level: the typed signer reaching Solana's standing devnet or testnet, the feature shipping in an Agave release behind a flag, or SIMD-0759 reaching Accepted with a feature key. **None has fired.** Adding a tag so that the level could move would be changing the rule in order to move the level.
- **The evidence that settles it, rather than the vocabulary.** The cluster's own `info.json`, read through a browser on 23 December, gives `status: running`, `ttl: 7d`, `created_at: 2026-12-17T19:50Z` — so it expires on **2026-12-24T19:50Z**. A `testing` level raised on 23 December would have been unwound inside thirty hours, which is what D246 warned against. The row's seven-day claim is confirmed, not stale.
- **Why a `curl` check could not see it:** the page renders client-side and the lifetime lives in the linked JSON. This is the same shape as the `x_none` finding of the same day — an absence read from a JavaScript-rendered page records a failed render, not an absence.
- **A test couples the vocabulary to a row.** `tests/test_levels_split.py` asserts that every `TESTING_WHERE` value appears in the built chains page, so a fourth value turns the suite red until some row carries it. The vocabulary change and the first row to use it are necessarily one commit, which is why the two could not be separated.
- **Alternatives considered:** adding `test-cluster`, shown as "test cluster" — the operator's own noun, from the cluster's own heading and Anza's announcement, so a tag that quotes the project rather than inventing a category. Rejected for now, not as a bad name: if a trigger fires, this is where to start. Also considered and rejected: widening `devnet`, which would conflate a project's standing devnet with a one-off fork cluster, the distinction a reader most needs.
- **Decided by:** the maintainer, on 2026-12-23. The question was put twice: once without D246 in front of them, which was an error by the assistant, and again with it, which produced this answer.


### D363 — Transport is `live` for IoTeX and THORChain on a change that is merged and in no release (2026-12-23)

**Decision:** both transport cells are `live`, and each says in its own text that the change is merged upstream and carried by no release, so an operator running a release does not have it.

**Why `live` and not `testing`:** the precedent is the Internet Computer's transport cell, which is already `live` on a merged, unreleased, unactivated dependency change and says so. Reading the same facts differently for these two would make the column mean one thing on one row and another thing elsewhere.

**What each change actually does.** IoTeX upgraded go-libp2p to v0.52 with TLS 1.3 and the X25519MLKEM768 hybrid group, and added a DisableNoise anti-downgrade; it was merged on 15 December 2026 and the newest node release is of 7 December. THORChain moved its peer layer to TLS 1.3 only, dropping the classical Noise handshake rather than keeping it as a fallback; it was merged on 21 December 2026 and its newest release is of 12 December.

**This moves a published figure.** `transport_shipped` counts the rows whose transport is in use, so two rows joining it changes a number on the Gaps page, which is why the choice is recorded here rather than left as a cell edit.

**Both cells state what the hybrid group does not cover:** it protects the key exchange and not peer authentication, which still uses each node's classical key.

**One claim was not carried across from another row.** The Bridges row said THORChain's classical Noise handshake "remains the fallback". The merge request's own description says the opposite — it "changes transport security to TLS 1.3 only (Noise is no longer offered)" — so the chain row follows the primary source, and the Bridges row needs the same correction.

**What neither cell claims:** that a hybrid handshake was observed. Both projects infer the group from the library's defaults, and the THORChain cell says so.

**Alternatives considered:** `testing` for both, rejected against the Internet Computer precedent; `partly-live` for THORChain because of the reported Noise fallback, rejected once the merge request showed Noise is removed; and waiting for a release, rejected because the column records what the code does, with the release gap stated.

**Decided by:** a seat, as an assistant default, on the maintainer's go for the eleven rows.

### D365 — Arweave's accounts stay `none`, although its founder published a direction (2026-12-23)

**Decision:** the cell is `none`, and its text says what was published and why it is not yet the organisation speaking.

**What was published.** On 12 December 2026 Arweave's founder posted "Notes on Post-Quantum Arweave #1": Arweave depends on no elliptic curve, RSA-4096 has been its key standard since 2018, and "fully post-quantum signature support is clearly needed in the near future". The core engineering crew favour hash-based signatures for wallets over lattice ones, through "the coming PQC hard-fork", with no scheme chosen and no date.

**Why it does not carry a level.** D330 says a post on an organisation's own channel counts whatever the medium, and that a personal account needs corroboration from a channel the organisation controls. This was a personal account; the Arweave foundation's own blog carries nothing on the subject; and the account that reposted it describes itself as a community aggregator of ecosystem posts.

**So this is the Internet Computer and Aptos position exactly**, where a staged plan from a named person on a personal account left both cells at `none`, and the row said what was published.

**The question this raised is now answered** (2026-12-24). Whether a repost by an ecosystem account corroborates a personal account was open when this entry was written, and D330 did not address reposts at all. The maintainer ruled that a repost, quote or like does not corroborate whoever owns the account, and the clause was added to D330 rather than recorded here. So `none` is no longer the reading that avoids a ruling: it is the ruling.

**What would move this cell**, for whoever re-searches it: Arweave stating the substance of the 12 December post on a channel the foundation controls. The post itself already names a component, wallet signatures through a hard fork, which is narrower than the product under D74 and enough for `planned` under D56 — so the only thing missing is the organisation saying it.

**This row is why the re-search was worth its cost.** The research proposed Arweave as "no post-quantum work found". Two stops the ordinary ones miss were the reason: arweave.org has no blog or news page at all, and the handle in the project's own repository is dormant and points readers to a separate account.

**Alternatives considered:** `planned`, rejected as resting on an unsettled reading of D330; and `research`, rejected because nothing built, benchmarked or prototyped is reported, only engineering discussion.

**Decided by:** a seat, as an assistant default, with the D330 question referred to the maintainer, **who confirmed the cell on 2026-12-24** and settled the question with a clause in D330.

### D367 — The Bridges THORChain row said the opposite of its own source, and `research` still stands (2026-12-24)

**Decision:** three statements in the Bridges THORChain row are corrected, and the `status` level stays `research`.

The row said "Unmerged work only: seven open merge requests ... (opened 3 Dec 2026, not merged)" and that
"the classical Noise handshake remains the fallback". Merge request !5443 was merged on 21 December 2026, and
its own description says the change makes transport security "TLS 1.3 only (Noise is no longer offered)".

Corrected: the layer's summary line, the layer's text, and the detail describing MR 1. The reference BR-0029
also called !5443 open in its title, so that is corrected too, and its access date moved to 2026-12-24.

**Why:** the row stated the negation of what its cited source says, and it had done so on the published site
since the merge. The category also contradicted the Blockchains row, which graded the same merge request
`live` on transport under D363.

**Why the level does not move:** the Bridges category grades the bridge. The merged work is Bifrost and TSS
peer-to-peer transport, not the Asgard vault signing, and no proposal names a post-quantum scheme for the
vaults that sign on external chains. `research` was the level before this correction and nothing in the
merged change bears on the criterion that set it, so keeping it needs no new ruling.

**How it was found:** a seat re-searching chains for another task read the merge request at its source and
reported that the row's second clause contradicted it. The error survived because the row was written on
14 December, before the merge, and a pinned citation keeps resolving after the thing it describes has moved.

**Alternatives considered:** moving the level, rejected as a maintainer question rather than a correction,
and referred as one; and correcting only the Noise clause, rejected because "unmerged work only" was the
phrase carrying the level's justification and was false by the same fact.

**Decided by:** an assistant for the corrections, as the conservative reading. **The maintainer confirmed on 2026-12-24 that `research` stands**, on the ground that the criterion setting the level is the vault signing and nothing merged touches it, and that the merged transport work is already graded separately as `live` on the Blockchains row under D363, so the merge is not unrecorded.

### D366 — A classical proof still required beside a hash-based one grades `live`, not `partly-live` (2026-12-24)

**Decision:** on the Rollup proofs verifier layer, a verifier that requires **both** a hash-based proof and a
classical one on every batch grades `live`. The surviving classical proof does not make the layer
`partly-live`. ZKsync's `ethereum-verifier` moves from `planned` to `live` on this rule.

**Why:** `partly-live` means "one part still classical", and that wording was written for a layer where the
classical part is a single point of failure. Here it is not. Both proofs must accept a batch, so an adversary
who forges the BN254 proof — the Ethereum Foundation's 6 December warning says to treat it as breakable even
classically — still cannot settle an invalid batch, because the hash-based proof would reject it. The
classical proof is redundant for soundness rather than load-bearing, which is the opposite of what
`partly-live` describes.

**What the row must still say, and does:** that the BN254 proof is not retired, that retirement waits on an
external audit and a formal-verification assessment, and that transaction signatures are untouched. `live`
grades the verifier layer, not the chain.

**Why not `production`:** that needs use beyond the provider's own announcement. The mechanism is readable in
Matter Labs' own contract and protocol documentation, but on a branch whose last commit of 7 December 2026
predates the staging and mainnet dates announced, while the repository's main line still wraps a single BN254
verifier. So the deployment rests on the announcement.

**Alternatives considered:** `partly-live`, rejected for the reason above, and because it would read as a
weaker result than `planned`-to-`live` while the security property actually improved; `production`, rejected
for want of evidence beyond Matter Labs' statement; and leaving `planned`, rejected because the milestone it
pointed at is the one Matter Labs now reports delivered.

**The rule depends on the composition being an AND, so that was read before the level moved.** In Matter
Labs' verifier the required proofs are each verified in turn and any failure reverts, all against the one
public-input array the executor computes and passes down, so "both accepted" cannot mean two proofs of two
different statements. The mode tag in the proof selects only whether the optional third lane is included;
it cannot drop the hash-based one.

**A contract named like the feature implements the opposite, and a later seat should not mistake it.** The
same repository holds `EraDualVerifier.sol`, which is an **or**-selector: it reads a type tag and routes to
either the FFLONK or the PLONK verifier. It predates this work, is about an older migration between two
classical provers, and is not in this path. Had the level been graded from that contract, the row would have
said the reverse of what is true, because an **or** makes soundness the weaker of the two proofs rather than
the stronger.

**What the conjunction does not cover, and the row says so:** the lane set itself is replaceable by a
protocol upgrade — there is no chain-admin setter, but a diamond cut restricted to the chain type manager can
install a verifier without the hash-based lane. Those keys are classical, so the property is post-quantum
soundness of settlement *conditional on the upgrade keys*. Requiring both proofs also makes settlement only
as available as the weaker proof, which is a liveness cost for a soundness gain.

**This rule is a precedent** for the other rows the category watches for the same pattern, Aztec Oxide among
them.

**Decided by:** a seat, as an assistant default, referred to the maintainer because it sets that precedent.
The composition, the governance bound and the classical nature of the quoted bit-count come from a
cryptography review; the bit-count rule itself became D370.

### D368 — XRP Ledger consensus moves to `planned`, on the project's own site rather than the X post (2026-12-24)

**Decision:** the XRP Ledger consensus cell moves from `none` to `planned`. The row cites the xrpl.org blog
post of 23 December 2026, not the X post that led to it.

**Why the level moves:** `planned` needs a commitment naming at least one concrete element, with a component
named more narrowly than the product. Ripple and the XRPL Foundation name validator signatures, "which
protect consensus and the connection between servers", and give a date: ready for a validator vote by the end
of Q1 2027. The cell was `none` on the ground that validators and consensus were "being assessed" with no
scheme or date; the date now exists. No scheme is named for the validator signatures, and no formal proposal
has reached XRPL Standards, so `planned` and not higher.

**Why the source is the blog:** the X post came from the `@XRP` account, which writes of Ripple and the XRPL
Foundation in the third person, and no page on either organisation's own site was found naming that handle as
theirs. Under D330 a level moves on a channel the organisation controls, and xrpl.org is one, so the question
of who runs `@XRP` does not need answering for this row. The X post is cited only as the post that carried the
announcement, and nothing rests on it.

**A commitment that slipped is recorded, not quietly replaced:** the row previously carried "detailed plan by
end-2026", and the 23 December post puts the technical roadmap in January 2027. Both are in the row.

**Alternatives considered:** moving accounts above `testing`, rejected because the four algorithms were tested
on AlphaNet, an experimental network, and the hybrid prototype on Devnet; and treating `@XRP` as a company
channel under D330, rejected as an unestablished premise the row does not need.

**Decided by:** a seat, as an assistant default.

### D369 — IoTeX keeps transport `live`, and the row says the anti-downgrade switch ships off (2026-12-24)

**Decision:** IoTeX's transport layer stays `live`, and the row states that the setting which refuses the
classical handshake defaults to off.

The row had said the merged change "refuses the older handshake rather than falling back to it". That is
wrong as a description of a node running defaults. The merged pull request **adds** a `disableNoise`
setting, and the node's source sets it to `false`, so by default a node offers the classical handshake
beside the post-quantum one. The row now says the setting ships off and what turning it on costs: peers
that speak only the classical handshake can no longer connect.

**Why `live` still holds:** the hybrid group is merged, works when enabled, and is a node-local setting
needing no fork. `live` on this site means shipped, not universally enforced.

**Why this is worth recording beside D363:** two chains now hold transport `live` on different footings.
THORChain's merged change is unconditional, making transport TLS 1.3 only with the classical handshake no
longer offered at all. IoTeX's is operator-gated. A later transport row should know which pattern it
matches rather than reading D363 as one rule.

**Also corrected in the same change:** the accounts summary said "the code is merged" where only the
verifier precompile is. The key registry has no code at the reviewed commit, so the line now says only the
verifier is merged.

**How it was found:** a cryptographic audit of the stored IoTeX repositories, verified independently
against the node's own source at commit `343fe785` before anything was changed — the switch's default, the
absence of any key-registry code in the full tree rather than the sparse checkout, and the absence of the
XMSS package that IIP-66 cites its own benchmarks from.

**Alternatives considered:** `partly-live`, rejected because that level has meant a testnet or part of a
layer rather than a default setting; and `planned`, rejected because the code is merged and works.

**Decided by:** the maintainer, on 2026-12-24, choosing to keep `live` with the condition stated.

### D370 — A bit-count for a proof system says whether it is classical or quantum (2026-12-24)

**Decision:** wherever the site gives a security level in bits for a **proof system**, it says whether the
figure is classical or quantum, and against which soundness regime. A bare bit-count for a proof system is
not published.

**Why:** the two kinds of figure are not comparable, and putting them in adjacent cells makes the site
itself the source of the confusion it exists to track. For a signature scheme such as ML-DSA, the NIST
category has the quantum adversary built into its definition. For a hash-based proof system, a figure from
the Ethereum Foundation's `soundcalc` is the round-by-round soundness of the **interactive** proof against
a **classical** adversary, before the Fiat-Shamir compilation that makes it non-interactive — the tool's
own documentation says the correspondence "holds for classical adversaries, but is different for quantum
adversaries in the quantum random oracle model", and that quantum compilation may come later.

So "128-bit ML-DSA" and "100-bit hash-based proof" in two cells of one table invite a reader to compare
numbers that measure different things against different adversaries.

**What a row must give:** the figure, whether it is classical or quantum, the regime it was computed in
(unique decoding or Johnson bound, never the conjectured regime), and the source that computed it. Where no
quantum figure has been published, the row says so rather than letting the classical one stand in for it.

**Scope:** every proof-system row, present and future, not only the one that raised it.

**Alternatives considered:** handling it in the row that raised it, rejected because the next row would
re-argue it; and publishing no bit-counts for proof systems, rejected because readers look for the figure
and the site already gives one for signature schemes.

**Decided by:** the maintainer, on 2026-12-24, choosing a binding rule over a single-row fix.

### D373 — A draft transport proposal with no released client grades `planned` (2026-12-24)

**Decision:** a TLS transport cell is `planned` where the only post-quantum transport a project has
published is a proposal, even when code for it is already merged, unless that code is in software a running
network's own nodes execute. `live` on this column is reserved for the latter.

**Why:** the five `live` transport cells all rest on the software a live network runs — Filecoin's Lotus,
the Internet Computer's replica, Fraxtal's endpoints, IoTeX's and THORChain's nodes — and the column's own
note says it grades the connections a chain's own software makes. A proposal plus an unreleased client makes
no connection on any network, so grading it `live` would make the word mean two different things in one
column.

**Why not `testing`:** the legend defines `testing` as "usable on a public testnet or devnet, in a pilot, or
in released software not yet switched on". A client with no release is none of those, and stretching the
word for one row would loosen it for every row that uses it.

**The two rows it governs today.** BNB Chain holds `planned` on draft BEP-708, which no node runs. Sei
joins at `planned` on draft SIP-9, whose code is merged in Axion, Sei's second client: public, with no
release, running no network, while the client Sei runs keeps its classical handshake. Both are the same
situation and now take the same level by rule rather than by argument.

**What would move Sei's cell:** a release of that client, or the code reaching the client a Sei network
runs.

**Alternatives considered:** `testing`, rejected above; and leaving the cell blank, rejected because the
category's note says a transport cell is written wherever a chain has published something about its own
connections, and Sei now has.

**Decided by:** the maintainer, on 2026-12-24, on a seat's recommendation, choosing a rule that names both
rows over a level argued row by row.

### D380 — The Bitcoin row follows Hashcover to Hashstone, and the Accounts level does not move (2026-12-24)

**Decision:** the Bitcoin `accounts` cell now records **Hashstone**, the 19 December revision of Hashcover,
and the row gains a dated detail for it. The 11 December Hashcover detail stays unchanged as history, the
same treatment [D247](#d247--the-bitcoin-row-follows-the-proposal-to-waystone-and-keeps-the-superseded-design-as-dated-history-2026-12-18)
gave the 7 December design when Waystone replaced it.

**What the revision is:** Hashstone is "Hashcover with the addition of P-521", an addition its authors say
came after significant community demand for additional ECC options. It adds secp521r1 Schnorr verification
to Hashcover's P2MR and SHRINCS opcode, and it keeps standalone secp256k1 usable in P2MR — the mirror of
Waystone's requirement that every key include secp521r1, SHRINCS or a hybrid.

**Why the row had to change:** the published cell said the competing design had "no P-521", which its own
authors had reversed five days before the row was last touched, and the word Hashstone appeared nowhere in
the data. This is the failure the repository already paid for on 22 December: a re-search that reads only
the sources a row cites cannot see a rename.

**The Accounts level stays `planned`.** The legend defines `planned` as "on a roadmap or in a proposal", and
the Levels section's rule is that a published proposal earns `planned` even unmerged. Hashstone is a rival
draft at the same maturity as Waystone: no numbered BIP, no activation date, and the level reflects
Bitcoin's own position rather than which of two proposals is ahead.

**Why not `testing`:** Hashstone's authors run a signet with its own explorer and promise binaries for three
implementations "soon", and `testing` is "usable on a public testnet or devnet, in a pilot, or in released
software not yet switched on". A test network run by the proponents of one unmerged proposal is not the
network the row grades, and [D373](#d373--a-draft-transport-proposal-with-no-released-client-grades-planned-2026-12-24)
settled the same question for a proposal whose code has no release.

**Two claims in the fact-check that the sources did not support**, and that the row therefore does not make:

- **Not the same philosophy bullets.** Hashcover had five, Hashstone has four: the bullet asking that other
  schemes be left out "without very clear rationale" is gone, and the last one was widened from a hash-based
  scheme to "a hash-based signature scheme or a larger ECC system".
- **Not the same authors.** The two sites' signatory lists differ by nine names in all — four from the
  Hashcover list are absent and five names are new — so the row says "the Hashcover authors", which the
  shared thread author and the site's own framing support, and claims no identity of the sets.

**Decided by:** an assistant, from the primary sources, and accepted.

### D441 — Ethereum's Accounts cell moves to Testing (devnet), on hegota-devnet-0 (2026-12-27)

**Decision:** Ethereum's Accounts cell moves from `planned` to `testing`, tagged `devnet`. The cell opens with hegota-devnet-0 and keeps its Hegotá sentences: the fork has no activation date, and the EF favours Q1 2027.

**The evidence, read at source on 27 December 2026:**

- ethPandaOps' spec for hegota-devnet-0 runs EIP-8141 Frame transactions with leanSPHINCS checked by the protocol verifier at `0x81a3` (CH-1234). The spec for hegota-devnet-1 records it as launched on 14 December.
- The devnet is public, with an explorer, a faucet and an RPC endpoint. Its genesis block is dated 14 December 2026, 11:19 UTC.
- In blocks 93,720 to 93,739, 346 transactions carried a proof frame to `0x81a3`, and all 346 succeeded (CH-1235). They were read with read-only calls, and no transaction was sent.

**Why it meets the rule.** D80 asks a Testing cell for a truthful tag, and D171 asks the Accounts layer for "a protocol feature on devnet". Signing checked by an application program does not count.

- A verifier the protocol defines for its own transaction type is that protocol feature: the thing D171 found missing on Solana.
- `devnet` is true. The operator and the kind of network are the same as for the devnets that already hold the Consensus cell at `testing`.
- D246's other worry does not apply: the nodes run several client teams' own branches, not one person's fork, and the network states no expiry.

**What the level does not claim:**

- **An older signature version.** The devnet runs leanSPHINCS with a 36-byte key and a 5,646-byte signature, which its own README gives as 143-bit. The draft has since moved to a 40-byte key and 6,772 bytes, and the cell says so. hegota-devnet-1, which moves to the newer parameters, had not launched on 27 December.
- **Nothing on mainnet.** Hegotá has no date, and leanSPHINCS is still under audit.

**Daisugi was read and does not count.** That devnet's leanSPHINCS check is a contract each account calls in its VERIFY frame, not a protocol verifier, so it is the application case D171 excludes.

**What moved with it:** the Blockchains legend counts and chart, the home chart and its numbers line (one more Testing, one fewer Planned), and the Ethereum page. No test pinned the count.

**Alternatives considered:** holding `planned` until hegota-devnet-1 runs the newer parameters. Refused: D171 asks for a protocol feature on a devnet, not the final parameters, and the Consensus cell is already at `testing` on devnets that ran earlier leanXMSS parameters.

**Decided by:** the maintainer, on 27 December 2026, choosing the recommended option on the evidence above, applying D80 and D171.

### D446 — Kaspa's Accounts cell moves to Testing (testnet), on Testnet 14 (2026-12-28)

**Decision:** Kaspa's Accounts cell moves from `research` to `testing`, tagged `testnet`. The Consensus cell stays `na` (proof of work).

**The evidence, read at source on 28 December 2026:**

- rusty-kaspa's tn14 branch sets `pq_activation` to always on for Testnet 14 and to never on mainnet, Testnet 10 and devnet (CH-1240).
- With it on, scripts can call `OpSphincs`, a pure SLH-DSA verify for all twelve FIPS 205 parameter sets, and `OpWotsC`, a one-time WOTS+C verify (CH-1238, CH-1239, CH-1241).
- Kaspa published the v2.3.0-tn14.1 pre-release on 25 December and a guide with public peer discovery (CH-1236, CH-1237).

**Why it meets the rule.** D80 asks for a true tag and D171 for a protocol feature. Both hold here.

- These are consensus script opcodes in the node, not a program an application deploys.
- `testnet` is true: the network is a Kaspa testnet by name and by node flag, run from Kaspa's own release.
- What stopped Solana's edgenet under D246 does not apply. The nodes run a project release, not one developer's fork, and the guide gives no expiry.

**What the level does not claim:**

- **Nothing on mainnet.** The mainnet parameter carries a note that the post-quantum and QuHash to-do items must be resolved first, and no KIP proposes the change.
- **A reusable account key.** WOTS+C is one-time, and the SLH-DSA opcode signs a 32-byte digest, which caps collision resistance near 128 bits whichever parameter set is used. The row says both.

**Old keys: "Separate account".** A post-quantum spend needs coins sent to an output whose script calls the new opcodes, and outputs locked to Schnorr or ECDSA keys keep working, as on the Nervos and Pearl rows. The suite requires the answer for any row at Testing or above.

**The source that pointed to it:** Kaspa's weekly developer roundup on X, 27 December 2026. kaspa.org links no X account, only a search, so the post is a lead and the row cites the code (`x_none` re-checked on 28 December).

**Alternatives considered:** holding `research` until a KIP exists. Refused: the levels grade what runs, and a public testnet from the project's own release is what Testing records.

**Decided by:** proposed by the assistant on the evidence above and approved by the orchestrator under the maintainer's standing rule that a level moves on the row's own sources, applying D80 and D171.

### D451 — Contract-only support is a tag on the Accounts badge, and "Usable today" is derived from it (2026-12-28)

**Decision:** a Blockchains Accounts cell may carry `via`, with two values. `contracts` shows "· contracts only" after the badge; `backup` shows "· backup key only". The badge reads level, then the `where` tag, then `via`: "Testing (testnet) · contracts only".

- `via` is allowed only on a Blockchains Accounts cell at In production, Live, Partly live or Testing; `build.py --check` refuses it on any other layer or category, and at Planned and below.
- A cell gets `contracts` when the chain's default account type still signs classically and post-quantum verification is reachable only through a contract the holder must deploy or move to, on a chain whose ordinary accounts are not themselves contracts. That sentence is the About page's.
- A cell gets `backup` when a post-quantum key can be registered on chain but cannot sign a spend yet.

**Usable today** is a line under each Blockchains row's name, in the list and the full table, never stored in the data. It is computed by one function, `usable_today()` in `pqsite/render/category.py`, which the row's line, its search words and the data export all call.

- **Yes:** In production, Live or Partly live, with no `via`.
- **Via a smart account:** those levels with `via: contracts`.
- **Not yet:** Testing and below, testnets included, and any cell with `via: backup`.
- **n/a:** an n/a Accounts cell.

The answer and the tag are words the "Filter rows" box matches; there is no filter button for them. The line is not shown on the chain pages, and no other category gets the tag or the line.

**Why:** contract-only support was visible only in the cell text, so a Partly live badge on Arc read the same as one on a chain whose own accounts sign post-quantum. A holder's first question is whether they can use post-quantum keys today, and the levels answer it only to a reader who knows the rule.

**Alternatives considered:** a separate Contracts layer, refused because a new layer enters the level summary and the overview bars (D310 kept "who can upgrade" as prose for that reason); prose only, as before; counting testnets as usable, refused because a testnet holds no funds.

**Decided by:** the maintainer, in the improvement plan's interview (plan #79 D5, D6, D25, D26), with the wording of the rule chosen there; the placement, the n/a answer, the Testing boundary and the search words are assistant defaults the maintainer accepted (plan #79 D18, D29, D30, D39, D41). No row carries the tag yet: it is applied row by row at each row's sources.

### D461 — The `via` tag is applied to eight Blockchains rows (2026-12-29)

**Decision:** of the 32 Blockchains rows whose Accounts level is Testing or above, eight carry `via`, each decided at the row's own sources under [D451](#d451--contract-only-support-is-a-tag-on-the-accounts-badge-and-usable-today-is-derived-from-it-2026-12-28):

- `contracts`: Arc, Stellar, X Layer, Avalanche, BNB Chain, Polygon PoS and SKALE. Each is a chain whose ordinary accounts are not contracts, where post-quantum verification is reachable only through a contract or smart account calling a precompile or verifier.
- `backup`: TON, where a wallet records hashes of post-quantum reserve keys that cannot sign a spend.

**The other 24 carry no tag:**

- their own accounts sign post-quantum: NEAR, Bittensor, Algorand, QRL, Sui, Aptos, XRP Ledger, Cosmos, TRON, Tezos, Canton, Zcash, Hyperliquid, Quantus, Abelian, Mochimo, Cellframe and ArcBlock;
- Ethereum: the devnet's frame transactions reach a verifier the protocol provides;
- Starknet: its ordinary accounts are already contracts;
- Kaspa, Pearl and Nervos: their ordinary outputs are already scripts;
- QANplatform: a second key in the client cross-signs; no contract is involved.

**Why Polygon PoS and SKALE:** the plan forecast five `contracts` rows. Applying D451's test to every row at Testing and above, as the plan asked, found two more with the same design as BNB Chain. The expected list was a forecast, not a closed list.

**Decided by:** the maintainer, for Polygon PoS and SKALE on 2026-12-29; the other rows are assistant defaults applying D451's test, as the improvement plan asked (plan #79 D26, D40).

### D452 — Old keys gains an eleventh label, "No migration yet" (2026-12-28)

**Decision:** `legacy_keys` gains an eleventh unranked label, "No migration yet", for a row whose project has published no plan or path. A Planned row whose published plan is silent on old keys takes "Not stated", as [D280](#d280--old-keys-are-labelled-with-ten-unranked-answers-not-a-graded-level-2026-12-21) defines it; one whose plan speaks takes the label its sources support. The n/a row (Zama) keeps no Old keys line.

**Why:** D280 gave the field only to rows with a published migration, so 67 rows answered nothing, and a reader could not tell "no migration" from "not looked at". D280 itself noted that, as a column, those rows would have read "No migration yet", never "not applicable", because they are the rows whose old keys are entirely exposed.

**Alternatives considered:** Old keys on Planned rows only; dropping the step.

**Decided by:** the maintainer, in the improvement plan's interview (plan #79 D12, D27), with the boundary between "Not stated" and "No migration yet" chosen there. This entry supersedes D280's scope ("each row with a published migration"); D280's ten labels and their boundaries stand. The label is added here; the rows are filled at their sources in a later change.

### D462 — Every Blockchains row except the n/a row must carry an Old keys answer (2026-12-29)

**Decision:** `build.py --check` refuses a Blockchains row without `legacy_keys`, except a row whose Accounts cell is `n/a`. All 101 such rows carry one; Zama, the n/a row, keeps none, as [D452](#d452--old-keys-gains-an-eleventh-label-no-migration-yet-2026-12-28) says.

**Why:** the Old keys answers were filled row by row; the check keeps a new row from arriving without one, so "no answer" never stands in for "No migration yet".

**Decided by:** an assistant default the maintainer accepted in the improvement plan (plan #79 D40).


### D464 — Circle's PQ Registry is named on every chain Circle lists, never as a migration path; Tempo's milestone keeps only the date its sources still agree on (2026-12-29)

**Decision:** two rules for the Blockchains rows.

- **Circle's PQ Registry.** Every row whose chain Circle's own launch list names carries one sentence in its "Old keys" text: a holder can record a post-quantum key there, but the registry checks no signature and protects no funds. It is never counted as the chain's migration path, and the label comes only from the chain's own plan. The sentence cites Circle's blog of 18 December 2026 and the registry's README (CH-1254, CH-1255). It is on 24 rows: the 27 chains Circle lists, less Codex, EDGE and Morph, which the site does not cover.
- **Tempo's milestone** moves from "By the end of Q1 2027: whole chain post-quantum" (2027-03) to January 2027 for the account signers (2027-01). Tempo's post-quantum page, read on 29 December 2026, gives the consensus upgrade no date, where its roadmap of 3 December gave the end of Q1 2027 for the whole chain (CH-1506, CH-0133).

**Why:** the registry launched on 27 EVM chains on 18 December 2026, and naming it on one row only would tell readers of the others nothing. Because it checks no signature, counting it as a path would overstate what a holder can do. For Tempo, the newer of its own two pages no longer gives a whole-chain date, so the Timeline keeps only the date both still agree on.

**Alternatives considered:** naming the registry on Arc's row only, Circle's own chain; keeping Tempo's end-of-Q1 date with a note that the consensus date is now to be announced.

**Decided by:** the maintainer, in interview, on 28 December 2026 ("Mention, never as a path") and 29 December 2026 ("Accounts Jan 2027 only"); plan #79 D43 and D44. The six rows the first pass missed were found by the plan's verification and completed in [D463](#d463--on-phones-the-level-filters-fold-under-filter-by-level-the-filter-hint-is-one-sentence-and-stacks-keeps-both-keys-sign-2026-12-29)'s change.

## Sources and citations


### D294 — A family is not a parameter set, and a certificate is not a product (2026-12-22)

**Decision:** two source rules, beside D284.

- A vendor listing an algorithm **family** never establishes a **parameter set**. "ML-DSA" does not
  establish ML-DSA-44, or 65, or 87. A cell naming a parameter set cites a source that names it.
- A **CMVP or CAVP entry establishes what the certificate covers**, not the key type a caller can create
  on a shipping product. A certificate listing "ML-DSA KeyGen/SigGen/SigVer" with no parameter set says
  an implementation passed NIST's tests, which is a different claim from a module offering that key to a
  user.

**Why:** a review proposed a seventy-cell table of chain schemes against HSM vendors, filled by reading
each vendor's family listing as a confirmation of every parameter set in that family. Utimaco disproves
the method: its page names ML-KEM, ML-DSA, LMS/HSS and XMSS/XMSS-MT and **no parameter set at all**,
while the table marked it confirmed for ML-DSA-44 and ML-DSA-65 and "in progress" for two SLH-DSA sets.
Sourced one row at a time instead, seven of fourteen vendors publish their parameter sets and six name
only the family.

This is D284's instinct applied to a second kind of claim. D284 stops a figure no source publishes; this
stops a specification no source publishes, which is harder to see because the family name is genuinely
there on the page.

**Alternatives considered:** leaving it as precedent inside the gap the seat wrote, which would make the
next reader of a vendor page rediscover it; recording only the certificate half. The rule is written
whole because both halves failed in the same table, and because every vendor page on the site — HSMs,
enclaves, custody, MPC — lists families.

**Status:** adds to D284 and supersedes nothing. Raised by the HSM seat, which applied it before it
existed and said so; decided by the maintainer.

### D295 — A "used by" link names a row that exists (2026-12-22)

**Decision:** a `see_also` names a row on this site. A thing that uses a product but has no row of its
own stays a detail with its own reference, and is not rendered as an unclickable name beside real links.

**Why:** the question arose on the HSM page, where Taurus has a Custody row and could be linked, while
Cosmos-KMS has no row anywhere and stayed a detail. Mixing the two would leave a reader unable to tell
which names they can follow. It also keeps the build's error on a dangling `see_also` meaningful: every
one of them is a real defect rather than a deliberate placeholder.

**Alternatives considered:** allowing named mentions beside the links, which is more complete but makes
the field two things at once — the same objection D282 raised against giving one level two meanings.

**Status:** decided by the maintainer on the HSM seat's question.

### D82 — Every status cites a source (2026-12-09)

- **Decision:** each category has its own reference file; every status cell carries numbered markers; each page ends with its reference list, and a global References page groups sources by section and marks their kind (official, media, X post). Every live, partial or planned cell cites at least one reference; the build fails otherwise.
- **Decided by:** the maintainer asked that the references be listed so it is easy to see which one backs each section; the format was an assistant default, accepted. First plan, D7 and its hard rule.
- **Why:** every fact has to be traceable.

### D83 — The primary-source rule is tested and kept (2026-12-10)

- **Decision:** a test checks that cells rest on primary sources. When it found 13 cells citing only media or third parties, each owner found the primary source or lowered the level to what primary evidence supports, keeping the media report as a lead. The test was not relaxed.
- **Decided by:** assistant, under delegated authority. First plan, D25.
- **Why:** the site's sourcing rule puts primary sources first; relaxing the test would have hidden the 13 cells.

### D7 — Standards become links, never a citation (2026-12-10)

- **Decision:** every mention of a standard (FIPS, SP 800, RFC, EIP, ERC, BIP, SIMD and others) is a marker rendered as a link to its official page. A standard link never counts as a reference, and a test finds unmarked mentions.
- **Decided by:** the maintainer asked for links to FIPS, RFC, ERC and other specs; the marker design was an assistant default, accepted. Plan D7.
- **Why:** a review of the plan found that a standard marker could have been counted as the citation behind a live cell.

### D10 — Contradictions fixed from primary sources (2026-12-10)

- **Decision:** every row where the site disagreed with a primary source, and the three unsourced claims, are fixed from the primary source, or their level or wording is lowered to what it supports, keeping the media report as a detail.
- **Decided by:** assistant default, accepted. Plan D10.
- **Why:** the maintainer found Bittensor shown as live while its cited signature named no post-quantum algorithm, and a review of the sources found 10 other mismatches.

### D16 — Pages that forbid copying are cited live (2026-12-10)

- **Decision:** pages whose terms forbid automated copying are cited with the date they were read; no local copy is kept.
- **Decided by:** the maintainer ("Cite the live pages only"). Plan D16.
- **Why:** those sites' terms forbid copying.
- **Alternatives considered:** the maintainer saves the pages and a copy is stored.

### D27 — Sources only, no hypotheses of our own (2026-12-11)

- **Decision:** every text on the site states only what a published source states: no "our reading", no inference, no computation of our own unless a source states it. "None found (searched date)" stays as the record of a search. Takeaways may turn cited facts into practical checks but make no prediction. The About page has a "What this site is" section.
- **Decided by:** the maintainer. Plan D27, applied in plan D30, D32 and D39, with a wording test.
- **Why:** the maintainer: the site gathers sources and does not create new assumptions or hypotheses.

### D39 — Uncited takeaways: one choice per item (2026-12-11)

- **Decision:** each uncited takeaway was cited, softened to what the cited facts show, or labelled as a practical check. The gap "Accounts move before consensus" had a typed, stale count: its counts are now computed from the data and its concluding sentence was dropped.
- **Decided by:** the maintainer, choosing the per-item recommendations. Plan D39.
- **Why:** these items broke [D27](#d27--sources-only-no-hypotheses-of-our-own-2026-12-11).
- **Alternatives considered:** dropping every uncited item; keeping them as they were; deciding item by item.

### D84 — Cite the best reference, with alternative links (2026-12-11)

- **Decision:** a reference links the most trusted source for the reader: for a cryptography paper, the ePrint page with the peer-reviewed venue in the title. A DOI or an open copy on a legitimate archive (HAL, arXiv, the author's page) may be added as an alternative link, never as a replacement.
- **Decided by:** the maintainer.
- **Why:** the link is chosen for the visitor: the most trusted and maintained source comes first, whichever copy is easiest to read.
- **Alternatives considered:** replacing two ePrint links with HAL copies (proposed by a research pass, rejected).

### D85 — X-post references name the handle (2026-12-11)

- **Decision:** every reference citing an X post shows its author as `Name (@handle)` in the publisher, with the handle taken from the URL, and a test checks it.
- **Decided by:** the maintainer, from the recommended option.
- **Why:** 32 of the 35 such references gave the author's name but put the handle only in the link.

### D54 — Schemes and parameters follow each row's sources (2026-12-11)

- **Decision:** every scheme a row lists must be named in the row's own text, with its source. A test checks it.
- **Decided by:** assistant, under delegated authority, after the maintainer's remark on the Taurus row. Plan D54.
- **Why:** the Taurus row claimed a hybrid X25519 + ML-KEM in production that its source did not state; an audit of every row found three more such cases.

### D57 — Other trackers listed, not used as sources (2026-12-11)

- **Decision:** the About page lists other tracking sites (DefiLlama's quantum-readiness page and CertiK's post-quantum migration page), one factual line each, with "They are not used as sources here."
- **Decided by:** the maintainer asked to list them as alternatives. Plan D57.
- **Why:** the maintainer wanted readers to see other trackers; [D27](#d27--sources-only-no-hypotheses-of-our-own-2026-12-11) keeps them out of the citations.
- **Status:** extended by [D187](#d187--alchemys-post-quantum-readiness-page-joins-the-other-trackers-2026-12-15) (Alchemy's page); the home page's link to the list is removed by [D444](#d444--the-home-page-no-longer-points-to-other-trackers-2026-12-27).

### D187 — Alchemy's post-quantum readiness page joins the other trackers (2026-12-15)

- **Decision:** the About page's "Other trackers" list adds Alchemy's "Post-Quantum Readiness by Chain" page, with one line drawn from the page's own description.
  - As for the others (D57), it is not a source: no row or status cites it, and the test that keeps tracker hosts out of the references covers it.
- **Decided by:** the maintainer ("Add also https://www.alchemy.com/quantum-readiness in the list of other tracking website").
- **Why:** not recorded beyond D57's reason, readers seeing other trackers.

### D353 — A fifth tracker joins the list, and no entry carries a third party's count (2026-12-23)

- **Decision:** the About page's "Other trackers" list adds the Blockchain Quantum Readiness Index (qrindex.org), with one line drawn from the site's own description. In the same change, the PQ Tracker entry's chain count is **removed** rather than updated, and no tracker entry carries a count of someone else's coverage.
- **Why the count goes rather than changes:** the entry said "73 blockchains"; PQ Tracker's own site now says 84, having gained 11 in about a fortnight. Replacing the figure would fix the page today and break it again within weeks, which is how it broke this time. The other three entries carry no figures at all, so dropping it also makes the list consistent.
- **A second unverified figure went with it.** The entry also claimed PQ Tracker grades on "nine levels", which is a claim about another site's scale and was never checked, unlike "eight layers per chain", which was. Removing one unsourced figure while leaving its neighbour would have been arbitrary. The entry now says the layers are "each graded" without asserting how many bands. The nine levels named elsewhere on the page are this site's own scale and are unaffected.
- **The qrindex entry carries the site's own caveats**, because they are unusually strong for a tracker: it says it is still being reviewed and refined, that its reports may include incomplete or incorrect coverage, its methodology is marked a draft, and its reports are described as AI-assisted. Its line names the multi-model evaluation pipeline, the 126 projects and the five readiness stages, and then those caveats.
- **No operator is named anywhere on qrindex.org**, which is recorded here because it is the kind of thing a later reader would want to know and will not find on the site. As for every entry since [D57](#d57--other-trackers-listed-not-used-as-sources-2026-12-11), it is not a source: no row or status cites it, and the test that keeps tracker hosts out of the references covers it.
- **Alternatives considered:** updating the count to 84, rejected for the staleness reason above; dating the count ("84 as of 23 Dec 2026"), rejected because it adds maintenance to a figure that serves the reader no better than its absence.
- **Decided by:** the maintainer, on 2026-12-23 ("Add also https://qrindex.org/ in the list of alternative quantum readiness website"), and for the count, choosing to drop it over updating or dating it. The stale figure was found by the seat reviewing an external improvement document, which had flagged it correctly.

### D444 — The home page no longer points to other trackers (2026-12-27)

- **Decision:** the home page's intro drops its closing sentence, "Other sites track the same migration: other trackers", which linked to the About page's list. The About page keeps its "Other trackers" section and every entry in it ([D57](#d57--other-trackers-listed-not-used-as-sources-2026-12-11), [D187](#d187--alchemys-post-quantum-readiness-page-joins-the-other-trackers-2026-12-15), [D353](#d353--a-fifth-tracker-joins-the-list-and-no-entry-carries-a-third-partys-count-2026-12-23)).
- **Why:** the maintainer judged it unnecessary on the main page ("no need to mention them in the main page").
- **Test:** the check that the home page linked to the list is inverted, so it now checks that the home page does not; the About-page checks are unchanged.
- **Decided by:** the maintainer, on 2026-12-27.

### D59 — The current classical scheme is cited (2026-12-11)

- **Decision:** each row's current classical scheme ("signatures today") is named in its text with a primary source, and the scheme test covers it.
- **Decided by:** the maintainer ("Yes, cite each"). Plan D59.
- **Why:** 14 chain rows named their current scheme with no reference.

### D63 — Rows from the project's own sources, not aggregators (2026-12-12)

- **Decision:** rows are built from the project's own code (pinned to a commit), docs, specifications, repositories or blog; media are fine as cited sources. Another tracker or aggregator may appear at most as one attributed detail, never as the basis of a level, scheme or parameter. A test enforces it.
- **Decided by:** the maintainer. Plan D63.
- **Why:** the privacy-protocol rows had been built mostly from one aggregator. The maintainer: "A media is OK/fine, but just don't dump all the information from another aggregator."

### D120 — Code references point to a commit, with lines (2026-12-13)

- **Decision:** a reference of kind "code" links the file at the commit that was read, never a branch, with a line range when lines support the claim. Official pages, papers and other kinds that live on a branch keep their branch link.
- **Decided by:** the maintainer, after asking whether code used for a row is cited with its project and lines.
- **Why:** a branch moves, so a link to it can stop showing what the row says; a commit link keeps the evidence fixed.

### D133 — On-chain reads as sources (2026-12-14)

- **Decision:** on-chain state that no document gives (a verifier address, a gateway route, a role holder, a contract version) may be cited from a read of a verified contract, with the chain, the address, the block number and the explorer link. Reads are read-only calls; nothing is signed or sent.
- The run read every open point the expert reviews listed: the Across light-client roles, the SP1 gateways' route histories, Base's enclave registry, Wormhole's Guardian-set expiry, the bridge behind each Across spoke, IBC Eureka's program keys and Ronin's CCIP lane.
- A read that could not be made is said so in the row, never guessed. HyperEVM's gateway history and the RMN 2.1.0 blessing rules are open.
- **Decided by:** the maintainer ("Allow explorer reads", and all the chain checks; plan D46, D56).
- **Why:** bridge security depends on deployed state, which code alone does not show.

### D134 — Singapore's sources (2026-12-14)

- **Decision:** the `mas` row is built from MAS's own consultation and advisory, saved by the maintainer from a browser.
- CSA's Annex A is not used, because the maintainer found it marked as restricted. The `csa` row's plan and procurement dates come from CSA's public sources only.
- **Decided by:** the maintainer (plan D37, D38, D43).
- **Why:** both hosts refused automated reads; a restricted document is not a public source.

### D135 — XDC Innovation Labs is cited by its own name (2026-12-14)

- **Decision:** XDC-PQ-devnet and the xdc.network Labs pages are published by XDC Innovation Labs, which XinFin's own docs never mention. The XDC row cites them as XDC Innovation Labs, never as XinFin's plan.
- An XDC level changes only on XinFin's own sources. The Labs roadmap's four phases, from an audit (Q2–Q3 2026) on, are a detail attributed by name.
- **Decided by:** assistant defaults the maintainer accepted with the plan (plan D15, D34).
- **Why:** the Labs organisation is unverified, shares no members with XinFinOrg, and says its publisher is separate from the website operator.

### D136 — Ronin's row follows its blog, not its docs (2026-12-14)

- **Decision:** Ronin's row describes Chainlink CCIP, which carries its transfers since April 2025. The old operator multisig is a dated "legacy, deprecated" detail.
- Read on Ethereum, the lane has a CCIP 1.5.0 path (RMN blessing required) and a 2.0.0 path (a 9-of-15 committee); Ronin now sends through 2.0.0.
- **Decided by:** an assistant default the maintainer left in place (plan D51).
- **Why:** Ronin's blog says the operator bridge stopped on 21 Apr 2025; its docs, which still describe the multisig, are older on this point.

### D137 — Avalanche Bridge and cbBTC cite their pages as links (2026-12-14)

- **Decision:** the Avalanche Bridge and cbBTC rows cite their public pages as links, read once; no copy is stored.
- **Decided by:** the maintainer ("Keep the links", plan D52).
- **Why:** the Avalanche support site's terms forbid robots and Coinbase's page refuses scripts, so no copy could be stored; the maintainer's saved copies may replace the links later.

### D146 — ECDLP LIVE on the assumptions page (2026-12-14)

- **Decision:** the assumptions page's erosion section gains one paragraph on ECDLP LIVE, a public daily elliptic-curve key recovery challenge run by cryptography.consulting. It gives the hardest curve ever solved there and the production curves never solved, with the date they were read.
- It is cited as a third-party source: its figures are live data, so the paragraph names the day they were read, and no copy is kept.
- **Decided by:** the maintainer, who asked for it, on the assistant's proposal.
- **Why:** it shows the classical state of the elliptic-curve problem with fresh public evidence, next to the published estimates in the table.
- **Alternatives considered:** a row in a category table (it is not a project migrating), or leaving it out.

### D159 — Contract code on Sourcify, values read from a node (2026-12-14)
- **Decision:** smart-contract source code is linked on Sourcify; where Sourcify does not hold a contract, on a Blockscout explorer page; an Etherscan explorer only where no other explorer covers the chain.
- On-chain values are read by a direct call on a public node at a stated block, and the reference names the block.
- The About page names these sources. No value on the site comes from Etherscan's API, so no "Powered by Etherscan" line is needed.
- **Decided by:** the maintainer ("could we use sourcify to read the code", "Sourcify, link it too", "Name blockscout in the website, check their terms", "Add also etherscan if used but try to use sourcify instead").
- **Why:** Sourcify holds verified sources openly; Blockscout's terms ask no attribution for links; Etherscan's API terms require one.

### D160 — Review findings partly applied or left out (2026-12-14)
- **Decision:** from the two expert reviews of this run, all agreed findings were applied, except:
  - the EIP-8483 citation on the staking page is applied as a link to Ethereum's row, under D20;
  - Lido's Simple DVT cluster clause is dropped, since Lido's docs have no page for it;
  - "four post-quantum guardian checks cannot fit in one transaction" is not written: the draft precompile's own Solidity figure (about 1.7 million gas for ML-DSA-65) would fit, so the page states that figure;
  - the HD-wallet gap omits "only research designs exist", which no source on the site supports;
  - two optional additions (a root-share figure, LBTC's fee approval) are left out to keep rows short.
- The triage's leave-out list stays out, except K3: the smart-contract review's agreed finding on EigenLayer's ECDSA certificates names the unaudited ECDSAStakeRegistry as an example of the other way a service checks ECDSA operators, so EigenLayer's details keep that clause with its code reference.
- **Decided by:** the maintainer ("Apply all agreed"); the partial applications are the seats' readings of the sources, accepted by the maintainer.
- **Why:** each left-out item lacked a source on the site or was optional.

### D165 — Expert review of the split and the upgrade paths (2026-12-15)

- **Decision:** a cryptography review and a smart-contract review read the new text in parallel and answered each other's questions. The maintainer applied every finding, minor ones included, using the merged wording where both rewrote the same text.
- Applied in part:
  - Ethereum step 1: the optional clause that the switch turning ECDSA off is itself signed with the ECDSA key was not added, to keep the step at three sentences.
  - Canton: the optional sentence on key management was not added; no stored source covers that documentation page.
  - Google Confidential Space: the proposed "tokens use RSA and ECDSA P-256" was corrected; Google's page lists those algorithms for signed container images, not for the token's own signature.
- The reviews themselves are never cited (D27).
- **Decided by:** the maintainer ("All, incl. minor"); the partial applications by the assistant, under delegated authority.
- **Why:** each upgrade step now says what an account or key still exposes after it.

### D166 — Posts on X read through a public mirror (2026-12-15)

- **Decision:** when X's own embed does not give a post's full text, it may be read through a public mirror of the post. The site cites the x.com link and quotes only words that match the post.
- NEAR's 8 December post (CH-0115) was read this way, and its consensus cell and milestone now cite it instead of a media report.
- **Decided by:** the maintainer.
- **Why:** not recorded.

### D173 — Circle's whitepaper cited from the PDF itself (2026-12-15)

- **Decision:** CH-0012 and ST-0003 now link the PDF of Circle's whitepaper ("Circle's Post-Quantum Security Roadmap", May 2026), instead of the 30 May Arc community post that announced it.
- The post stays cited as its own references (CH-0868, ST-0011), for what only it says: a post-quantum signature scheme in beta at Arc mainnet launch. It is not an alternative link (`also`), since those are other copies of the same document and the post is a separate announcement.
- Arc's "permissioned proof-of-authority" validators now cite Circle's validator announcement (CH-0015): neither the whitepaper nor the post says it.
- **Decided by:** the maintainer's rule to cite the best reference ([D84](#d84--cite-the-best-reference-with-alternative-links-2026-12-11)), applied to these two references.
- **Why:** the reference title said "whitepaper" while the link pointed at the post.
- **Alternatives considered:** linking the arc.io landing page of the whitepaper; adding the PDF as a new reference and leaving CH-0012 and ST-0003 on the post.

### D176 — A dated strip of standards on the Algorithms page (2026-12-15)

- **Decision:** `data/standards-timeline.json` lists the standards milestones, each with a date read from the cited document, a text, `std:` references and a state, drawn as a strip on the Algorithms page.
  - Items: RFC 8391, RFC 8554, SP 800-208, FIPS 203/204/205, HQC's selection, the final IR 8547 with FIPS 206 still in progress, and IR 8547's 2030 and 2035 dates.
  - NIST and the IRTF only; CNSA 2.0 is left out.
  - The build refuses an item marked done with a future date, and one marked planned with a past date.
- **Why:** the maintainer chose a timeline of standards among the graphs.
- **Decided by:** assistant default, accepted by the maintainer (plan #72 D21); the past-date rule and the item wording from the cryptography review (D177).

### D177 — Two cryptography reviews in plan #72 (2026-12-15)

- **Decision:** the cryptography expert read the checklist notes before they were built, then the strip and the nine blocks as written.
  - First review: 12 sentences corrected, no state changed. For example, Cellframe's scheme is pre-standard Dilithium, and an account is not called post-quantum while a classical key can still sign.
  - Second review: 8 of 10 findings applied. The main one: FIPS 206 had been dated with the month IR 8547 was published, so the item now records IR 8547's publication and says it gives no date for FIPS 206.
  - Not applied: RFC 8554's April 2019 was checked and kept.
  - Left for the next plan: whether Quantus's "ML-DSA-65" is FIPS 204 or older Dilithium; no stored code settles it.
- **Why:** the maintainer's standing rule that cryptographic claims go through the expert.
- **Decided by:** assistant, under delegated authority. Plan #72 D23.

### D189 — Where a source enumerates its own exposure, the row carries every item (2026-12-17)

- **Decision:** when a project states how many places its own design is exposed, the row reports all of them or states plainly which it omits and why. A row may not quote the count and then describe a subset.
- **Why:** the SP1 row quoted a statement that elliptic curves appear in "two places" and described only the on-chain wrapper, leaving the second — a curve inside the proof system's memory argument — unmentioned. That inverted the meaning: a reader concluded the core was hash-based and the single curve replaceable, when the proof's soundness rested on a discrete-log assumption as well. Found by the fourth expert review of plan #73.
- **Alternatives considered:** keeping the shorter row and relying on the cited source for the remainder, rejected because the row's own sentence was then self-contradicting.
- **Decided by:** an assistant default, applied in plan #73 after the review; awaiting the maintainer's confirmation.

### D195 — Every GitHub reference names a commit, whatever its kind (2026-12-17)

- **Decision:** D19's rule, that a GitHub file or folder link names a commit and never a branch, applies to every reference, not only those with `kind: "code"`.
  - Where a cited document has not changed since the row read it, the reference is pinned to the current commit, which asserts nothing new.
  - Where it has changed since, the reference is pinned to the version the row was written from, and the re-read is recorded as a follow-up. Pinning such a link to today's commit would move the citation to a document the row was never written against.
- **Why:** the narrower filter exempted exactly the links most likely to move. On 17 Dec 2026 BEP-736, cited on `master`, was revised the same day BNB Chain announced its hard fork, raising ML-DSA-44 to ML-DSA-65; the site's parameter and "the specification" then disagreed under one URL, and the rule that exists to prevent this did not look at that reference.
- **Alternatives considered:** leaving specification links unpinned so they always show the current text, rejected because a row states what it was written against and a reader must be able to see that version.
- **Decided by:** the gap identified by the seat writing the Node upgrades tests (plan #73, T19); an assistant default, awaiting the maintainer's confirmation.

### D199 — A height fixed by a specification, plus a dated reading of the chain, satisfies M4 (2026-12-17)

- **Decision:** where an upgrade activates at a block height fixed by the project's own specification, an activation may be stated once the chain has passed that height, cited to a dated reading of the chain, even when the project has published no announcement. The row must say that no announcement was found, with the date it was checked.
  - Applied to Zcash NU8: ZIP 280 fixes height 3,685,000, the chain passed it on 17 Dec 2026, and the row now carries both the dated reading and the absence of an announcement. The level stays `partly-live`.
- **Why:** the chain is the primary source here, and an explorer is the instrument that reads it, not a third party making a claim about the project. The specification supplies the rule and the chain supplies the fact; together they are stronger evidence than a press release, which is why holding the level at `testing` while the chain has demonstrably passed the activation height would make the site less accurate rather than more careful.
- **How this differs from the Canton entry decided the same day (D-note below), which went the other way:** Canton's activation is an operation someone performs and reports, with no height to observe and no reading that showed it had happened, so its status went back to `released`. The test is not "official or third-party" but **whether the activating event is publicly observable and was observed on a stated date**. A deterministic height passing is observable; an operator action is not.
- **Alternatives considered:** waiting for an official announcement, rejected because the activation is already true and the site would be silently behind; and leaving the row without the caveat, rejected because the Node upgrades entry carried it while the chain row, which is what justifies the level, did not.
- **Correction, same day: the removal this entry claimed was incomplete.** The caveat was taken out of the chain row's layer text only. It survived in the row's milestone text and in the Zebra 8.0.0 entry, so Blockchains, the home page, Timeline and Node upgrades contradicted each other for four commits, and this log asserted a removal the data had not received. Both fields are corrected and both now cite the announcement. A rule in `tests/test_coverage_data.py` fails when any field denies an announcement the site cites. **Its first version asked that of each file on its own, and so did not cover this case at all:** the contradiction spanned two files, the node-upgrades entry denying what the chains data cited, so the exact repeat - one field corrected and its sibling in another file forgotten - passed green. The validator built that state and ran it (finding V1-13). The rule now reads the union of the data, which names both files on the reverted state.
- **Status, added the same day: the case that prompted this rule did not need it.** Hours after it was written, the maintainer supplied Zcash's own announcement, published at 03:51 UTC on 17 Dec 2026, that the upgrade "has successfully activated on mainnet". The row now cites that, and the "no announcement found" caveat is removed as false. **The rule below therefore stands as reasoning and has not actually been relied on.** It should be confirmed or dropped on its own merits, not on this case.
- **What this says about the search that preceded it:** the absence was concluded after reading two project blogs and the community forum, and **not the project's own X account** — a channel the site's own data records for this very row. A source that exists and was not found is worse than one that does not exist, because the conclusion looks researched.
- **Decided by:** found by the validator in plan #73 (finding V1-3), which reported that the entry was candid and the row was not, and whose first proposed remedy — a primary citation dated on or after the activation — turned out to be available; an assistant default, awaiting the maintainer's confirmation.

### D220 — A reference's date is not evidence that a row was re-checked (2026-12-17)

- **Decision:** correcting a reference's publication date does not move the `as_of` of any row that cites it, and so does not move that page's `lastmod` in the sitemap.
  - Applied in plan #74 to HW-0003, the Blockstream quarterly update, whose date went from the bare year `2026` to `2026-11-05`. Nineteen citations stopped showing only a year; no `as_of` moved.
  - Built pages do change, because a reference's date is rendered wherever the reference is cited. Five changed here, which is the expected result and shows the citation is live on each of them.
- **Why:** the two dates answer different questions. A reference's date is metadata about the source, fixed by whoever published it; a row's `as_of` is this site's claim about when it last read the project. Correcting the first is not evidence about the second.
- **What moving `as_of` would have asserted:** that five rows were re-verified on 17 December 2026, when one metadata field had been fixed and no project channel had been read again. That is the quiet overstatement this plan exists to remove, and it would have been published as a `lastmod` telling search engines the pages held newer information.
- **What does move `as_of`:** reading the project's own channels again, and recording either what was found or that nothing was found on a stated date. The second is a claim like any other, as recorded in [D215](#d215--the-wallet-news-refresh-of-17-december-2026-and-what-a-nothing-found-sentence-must-say-2026-12-17).
- **Alternatives considered:** moving `as_of` so that a reader sees the row changed, refused because what changed is a citation's metadata and not any claim the row makes; and leaving the year in place to avoid the question, refused because a bare year is not a date and nineteen citations were showing one.
- **Decided by:** the maintainer's reviewer, on a correction proposed and applied by an assistant in the same plan.

### D237 — A standard's number may carry the document's own title, quoted (2026-12-18)

- **Decision:** each standard in `data/standards.json` holds `title`, the title of the document it names, copied verbatim from the issuer. A marker written `[[std:<id>|title]]` renders the number and that title in quotation marks inside one link — `EIP-8483 "Post-Quantum Material Registration"` — and a bare `[[std:<id>]]` renders the number alone, as before.
  - **The quotation marks are the point.** They say the words are the document's own title and not this site's paraphrase, which is how the data already cited CPS-0027 and TIP-899 by hand.
  - **Asked for, not automatic.** The build refuses `|title` on a standard that has no title.
  - **Every `[[std:` must begin a marker the build can render.** A marker the renderer cannot read is not dropped and does not fail: it is printed to the page as its own source text, since `REF_MARKER` refuses anything holding `std:` or a pipe and the unmarked-standard test looks for an upper-case series word. A build error is the only guard there is, so a missing bracket, an upper-case id or a title typed into the marker all fail the build.
  - **And no built page carries a `[[` at all.** The check above knows the marker forms it was written for; this one knows none of them, so it also catches a form invented later. Measured before it became a rule: no page of the site as built carries one. `[[CH-0054|the EF's plan]]` is the proof that the two are not the same guard — it passes validation with 0 errors and is caught only on the page.
  - **Three standards have no title and keep the field out:** FIPS 206 is unpublished, NIST's additional-signatures process is a process rather than a document, and SIMD-0714's own title field holds only the series word.
- **Why:** a reader meeting "EIP-8483" or "FIPS 204" learns nothing from the number. The maintainer asked for the easier-to-understand name beside it.
- **Why it is not rendered at every marker:** the data holds 434 standard markers, and the prose already glosses many of them by hand — "Draft [[std:eip-8141]] (frame transactions)", "[[std:fips-205]] ({{slh-dsa}})". Expanding every marker would print the gloss twice and roughly double the length of table cells that exist to be scanned, so the expansion is asked for where it helps and left out where the sentence already explains.
- **What the titles rest on:** each one was read from the document itself or from the issuer's record of it — the proposal's own front matter in `ethereum/EIPs`, `ethereum/ERCs`, `bitcoin/bips`, `cardano-foundation/CIPs`, `near/NEPs`, `stellar/stellar-protocol` and `solana-foundation/solana-improvement-documents`, the publication's cover page or its CSRC publication page for NIST, and the IETF Datatracker document record for an RFC or an Internet-Draft. None was written from memory.
- **Where the word budget counts them:** `visible_words` counts a shown title's words, so a cell cannot grow past the 25-word limit unnoticed by asking for one.
- **Alternatives considered:** expanding every marker, refused for the reason above; a tooltip or a popover on the number, refused because the site indexes only what a page displays, and a title no page displays could not be searched; a short gloss of our own beside the official title, refused because 65 glosses would be unverifiable text in a tracker whose rule is that claims come from sources; and a standards list page, not refused but left out of this change — see below.
- **Not done, and left as named tasks:** no page of this site asks for a title yet, so the field reaches no reader until the prose markers are applied; the list of those edits was handed to the run's orchestrator rather than applied here, because `data/categories/chains.json` belongs to another seat. The site also has no page listing its standards, so there is no one place where a reader can read "EIP-8483" against its title. A "Standards" section or page, built from `standards.json` as the References page is built from the reference files, would show all 62.
- **Decided by:** an assistant default, applied in run 33 and awaiting the maintainer's confirmation, under the request for "the EIP title (easier to understand name) with the EIP number".


### D253 — A dated absence may not be republished without re-checking it (2026-12-18)

- **Decision:** an absence claim taken from a row ("none found", "no plan published", "no such proposal") may be used in a card, deck, post or other published asset only if the search is re-run on the day that asset is published, and the asset carries that day's date. If the search cannot be re-run that day, the claim is dropped rather than hedged.
- **Decided by:** the maintainer, after two absence claims were answered on 18 December 2026.
- **Why:** [D71](#d71--the-first-level-scale-and-a-dated-none-2026-12-09) makes a row's absence correctly scoped, because the cell carries its own search date and is read with it. A published asset carries no such date and is heard in the present tense, so the scope that made the row honest is stripped on republication. On 18 December the Aptos row's "no such proposal in Aptos's mainnet proposals as of 1 Dec" and the Avalanche row's "no Ava Labs publication of it was found" were both answered by sources the maintainer supplied, within hours of each other.
- **Alternatives considered:** hedging the claim on the asset, for example "no plan appears to have been published". Rejected, because a hedge keeps the assertion while removing what made it checkable.
- **Note on what went wrong:** neither claim is established to have been false when written. The only dated counter-evidence for Aptos, AIP-137's status commit of 7 December, is later than the search that recorded the absence. The rule exists because a true claim expires, not because a search was poor: a control aimed at research quality would have caught neither case.
- **The row end of the same event:** [D251](#d251--avalanche-accounts-move-to-testing-after-quill-and-a-searched-absence-claim-is-withdrawn-2026-12-18) withdraws the Avalanche claim in the row itself, rather than annotating it beside a new citation, because a claim that we searched and found nothing is a claim about our own searching. This entry governs the other end: what may then be said in something the project publishes. The two were written from opposite directions on the same day and should be read together.
- **A wider form of the same test:** if a claim survives only on a distinction its reader will not make, it has already failed as published text. The Aptos claim could be defended for an hour on the difference between an improvement proposal and an on-chain governance vote. A reader does not perform that distinction, and the defence collapsed when the proposal was found.


### D256 — Every reference id is padded to four digits, and the files are kept in id order (2026-12-19)

- **Decision:** a reference id carries four digits, `CH-0001` and not `CH-001`, in the reference files and in every citation. Each `data/references/*.json` is kept in ascending id order, and `tests/test_reference_ids.py` fails on an id that is not `<PREFIX>-<digits>`, on a file holding two widths at once, on an id under four digits, and on a file whose ids do not ascend.
- **Why:** an id is a string and the files are ordered by hand, so the order is the text order, and `CH-1000` sorts before `CH-998` because "1" precedes "9".
- **It was no longer hypothetical when this was written.** `CH-1000` and `CH-1001` had been allocated, and `data/references/chains.json` held exactly one pair out of text order, `CH-999` followed by `CH-1000`, while being in perfect number order. That is the whole defect in one line: the file was right by the convention a reader applies and wrong by the one a sort applies.
- **What the padding is for, exactly:** it makes the text order the number order again, for a reader scanning the file, for a seat looking for the next free number, and for any sort anywhere that does not know the convention.
- **The rule above 9999:** the file is widened to five digits for **every** id it holds, in one change, never for the new id alone. The test enforces one width per file, so a lone wider id fails and a complete widening passes; that is the same defect at the next power of ten, and this is what stops it being rediscovered.
- **What it touched:** 1,679 ids and 9,604 occurrences across 103 files, plus 60 rebuilt pages. No reference was renumbered and no text was rewritten: reversing the padding returns 154 of the 164 changed files byte-identical to the previous commit, five are the reordered reference files holding the same entries in a new order, and five are this log and four test files changed by hand for the reasons below.
- **Five files were reordered:** `algorithms`, `bridges`, `node-upgrades-l1`, `rollup-proofs` and `timeline` each held at least one entry out of sequence. The entries were moved, not renumbered, and the move was checked to leave the set of entries identical.
- **Three tests expected exactly three digits** (`test_new_rows`, `test_guidance_rows`, `test_wrapped_assets`) and now accept four or more, so the widening above does not break them either.
- **A test whose subject is the id format keeps its own ids unpadded.** The first pass padded the literals inside `tests/test_reference_id_order.py`, which broke `test_text_sorting_is_what_this_guards_against` outright and would have quietly emptied `test_a_four_digit_id_follows_the_three_digit_ones` and `test_leading_zeros_do_not_change_the_number`. Those ids demonstrate the defect and `id_order`'s tolerance of either width; they are not citations, so they were restored and a comment now says why.
- **Old entries of this log were padded too**, so that an id quoted in a past decision still names a reference that exists. The decisions themselves were not touched, and the test deliberately does not read this file, so an entry may still quote a historical id in its old form when it is discussing the change itself.
- **Why a test and not a build check:** the loader reads the references into a dictionary, where a file's order is not data and cannot be checked. A rule about how the repository's own files are stored belongs in a test over those files, and keeping it out of validation leaves every test fixture free to use the malformed or unknown ids it needs to exercise an error path.
- **Relation to [D252](#d252--reference-ids-sort-by-their-number-not-by-their-text-2026-12-18):** that entry fixes the same defect at the other end, by sorting the references page on the number at render time, and it refused padding as too wide a change. Both now apply, and they are complementary rather than duplicated.
  - **Each one alone fixes the page.** With the padding in place and `_references_by_file` left as a plain text sort, all 1,676 ids then in the data listed in number order across all 26 prefixes. `id_order` reaches the same result by another route, and reads a padded id as the same number, which D252's own `test_leading_zeros_do_not_change_the_number` already proved.
  - **Only the padding reaches the files.** `pqsite/render/references.py` holds the only sort of reference ids in the package, so `id_order` settles that one call site; a page, a report or a script written later that sorts ids would meet the defect again, because the convention lives in a function rather than in the data.
  - **What is superseded, and what is not.** D252's clause that the reference files "are not kept in id order, and that is left alone" no longer holds; the rest of the entry stands, and the comment in `tests/test_reference_id_order.py` that recorded the same choice was updated to point at the test that now covers the files.
  - **What padding does not buy, said plainly:** appending `CH-1000` after `CH-999` puts it in the right place in the file either way. Padding is not what keeps a hand-maintained file in order; it is what makes the order the same under every reading of it.
- **Alternatives considered:** sorting numerically and leaving the ids alone, which is D252, not taken as the whole answer because it leaves the files themselves ordered by text; padding only ids from here on, refused because two conventions in one file postpone the scramble instead of preventing it; and leaving the defect until a file passes 999, overtaken by events, since it had.
- **The cost, recorded because it was the stated objection:** 9,604 occurrences across 103 files is a wide change for a defect a sort key also addresses, and it adds a line to `git blame` on every data file. The maintainer weighed that against a one-off and chose the one-off.
- **Decided by:** the maintainer, after the defect was found by the seat holding the chains file, which had already shipped the sort key; the padding width, the per-file width rule and the test's contents are an assistant's, under that decision.

### D252 — Reference ids sort by their number, not by their text (2026-12-18)

- **Decision:** the references page orders ids with `id_order` in `pqsite/render/references.py`, which sorts on the prefix and then the number as an integer. `tests/test_reference_id_order.py` guards it.
- **Why:** sorting ids as text puts `CH-1000` before `CH-0998`, because "1" sorts before "9". The chains section reached 999 references today, so the next id allocated would have rendered in the wrong place on a public page.
- **Nothing was failing.** The bug could not appear while every section held fewer than 1,000 references, and no test covered the ordering, so it would have shipped silently as a scrambled list. **This is the second thing found today that the build cannot catch**; see [D254](#d254--a-conflict-under-docs-is-resolved-by-rebuilding-never-by-hand-2026-12-18).
- **Reference files are not kept in id order, and that is left alone.** Five of them (`algorithms`, `bridges`, `node-upgrades-l1`, `rollup-proofs`, `timeline`) hold at least one id out of sequence, because an id added later is sometimes placed beside the entry it belongs with. The page sorts at render time, so the file order does not matter, and a test asserting one was written and then removed rather than reorder five files to fit it.
- **Status: that bullet is superseded** by [D256](#d256--every-reference-id-is-padded-to-four-digits-and-the-files-are-kept-in-id-order-2026-12-19), which pads every reference id to four digits and keeps each `data/references/*.json` in id order, reordering those same five files. The rest of this entry stands, and `id_order` reads a padded id as the same number.
- **Alternatives considered:** zero-padding every id to four digits, refused because it rewrites every id in every data file and every citation marker on the site for a problem a sort key solves; leaving it and allocating `CH-1000` anyway, refused because it ships a visibly mis-ordered page.
- **Decided by:** the assistant, on hitting the ceiling while allocating ids for the Aptos row. The maintainer has not reviewed it.

### D257 — Signature-free consensus research is recorded on the Stellar and Aptos rows, and moves neither level (2026-12-19)

- **Decision:** the signature-free consensus work of 17 December 2026 goes on both rows as details, with a clause in each `consensus` cell. **Stellar stays `planned` and Aptos stays `none`.** Both rows' `as_of` moves to 2026-12-19.
- **Why it belongs on these two rows and nowhere else:** the authors are at the Stellar Development Foundation, Aptos Labs and HKUST (Guangzhou), and these are the two rows whose `consensus` cell records no published design. It is the only substantial public work on how either network's consensus could go post-quantum.
- **Why it moves nothing.** A blog post and two papers by employees are not a roadmap. Stellar's own line is still that network integrity will be addressed through a protocol upgrade to SCP, and Aptos has published nothing: none of its 148 AIPs proposes post-quantum consensus, re-checked on 19 December. **The cells say in as many words that this is research by employees of both and not a plan of either network**, so a reader cannot mistake it for one.
- **What it does change is how the gap reads.** "No post-quantum signature plan for consensus" sounds like a chain simply being behind. For a validator set in the tens to low hundreds it is weaker than that, because a signature-free protocol with published benchmarks is a real alternative: Simple-IT commits in under 600 ms with 50 validators on three continents, within 10% of the same protocol on BLS12-381.
- **The cost is recorded beside the benefit, as a property and attributed to nobody.** An HMAC tag is not transferable, which the post itself explains. The consequence the post does not draw is that evidence of equivocation which any third party can check disappears, and slashing and after-the-fact attribution rest on exactly that. The row states it as a property of the approach rather than putting it in the authors' mouths. The same applies to pairwise channels suiting small validator sets.
- **Sources: the papers are cited beside the blog, not the blog alone**, because the papers are the durable record. **arXiv:2606.14404 is cited at v2**, whose own arXiv note says it fixes a number of correctness issues, so citing v1 would point at a version its authors have corrected.
- **Alternatives considered:** moving Aptos's `consensus` off `none`, refused because employees' research is not a published plan and the AIP index confirms there is none; leaving the work out entirely, refused because it is the only public design for either network and its absence made the gap read as inactivity; citing only the blog, refused because a blog post can be edited or taken down.
- **Decided by:** the maintainer, who asked for the paper to be followed up after a cryptography review; the levels holding, and the wording, are the assistant's under that decision.


### D259 — A source with no publication date of its own says "undated" (2026-12-19)

- **Decision:** a reference whose `date` is empty renders the word **undated** where its date would be, in a page's own reference list and on the References page alike. The word stands in the date's place, so it answers the question the reader is asking there.
- **Why:** the project's source rule is that a reference carries the day the source was published and the day it was read, and that a source publishing no date of its own is **said to be undated** rather than guessed at or left blank. The renderer dropped an empty `date` silently, so such a source showed its access date and nothing else, and a reader could not tell "this source carries no date" from "nobody wrote one down".
- **Scale:** of 1,691 references, **397 carried no publication date** when this was measured, before the three dates below were recorded — 243 `official`, 137 `code`, 14 `third-party`, 3 `paper`. Most are legitimately undated: 97 are documentation pages, 7 are repository roots, and the rest are undated pages of other shapes. **392 are undated now and 254 carry the word**, the difference being the pinned sources excluded below; 48 of the 66 pages changed, and the other 18 cite no undated source.
- **A URL pinned at a commit is not undated, and that excludes 138 of the 397.** The commit fixes which version was read, which the source rule ranks above an access date, so the word would understate it. Two measurements settled this, rather than the rule's wording:
  - **The axis is the pin, not the kind.** 23 pinned references are `official`, not `code` — the BOLT specifications, Elements documentation, SIP-028 — and 22 `code` references are not pinned at all, being a repository root, an API documentation page, a block explorer address or a REST endpoint. Keying on `kind` would have mislabelled 45 references.
  - **Several pinned titles already name the commit**, for example "BOLT #3: funding transaction output, a 2-of-2 multisig (commit 1914628)". An automatic marker for pinned sources would print the commit twice, which is why none was added.
- **Six references would have carried a false "undated", and they were settled before this shipped**, in the change that precedes this one. Their URLs — five blog posts and a press release — showed a publication date existed and had never been recorded. Each was read again and three state a date, now recorded: `CH-0875` (2026-12-01), `HW-0004` (2026-03-31) and `OR-0010` (2026-12-06). The other three state none and keep the word honestly: `BR-0015` and `OR-0011` are the same Wormhole post, whose served HTML carries no publication field at all, and `CU-0047` is a PDF whose text cannot be read, its file metadata giving a creation timestamp rather than a date the document states.
  - **Correction, the same day: the Wormhole post does carry a date, and `BR-0015` and `OR-0011` now record 2026-11-04.** The sentence above was written from the HTML a plain fetch returns, which holds no publication field. Read in a browser, which runs the page's scripts, the post shows **November 4, 2026** under its title. So two of the three "state none" were still a false "undated", and the fetch tool was the limit, not the source.
    - **It is a living post, and that is why the date is the right one to record.** It lists five revisions — 4 November 2026, 7 August 2026, 21 April 2026, 21 August 2025, 30 June 2025 — and states no original publication date, so the date shown is its latest revision. That revision is also the one this project cites: the Linea, Moca and Plume deprecations of 2 December 2026 are announced in it.
    - **The lesson is about the tool, not the page.** A served page with no date field may still display one, so "the fetch found no date" is not "the source has none". Where a date decides a claim, the page is read as a reader sees it before the absence is recorded.
  - **Why that order mattered.** Before this change the pages were silent about those six; after it they would have asserted something false about them. A silence that happens to mislead is a gap; a stated "undated" on a post that visibly carries a date is a claim of our own making, and the sort a reader checks.
- **The wording was not hedged to cover them.** "No publication date recorded" describes our record rather than the source, which is the ambiguity this entry removes, and it would have weakened the word on all 256 to excuse six.
- **Both renderers, because there are two.** `base._ref_item` draws a page's own reference list and `references._reference_item` draws the References page, over the same fields in near-identical code. They now share one helper, `base.date_or_undated`, and `tests/test_undated_references.py` fails if only one of them is changed — which was checked by reverting each in turn.
- **No style was added.** The word is wrapped in a `span` so the site's own convention holds and a test can target it, but `style.css` is untouched: how it should look is the maintainer's to decide, and an unstyled word reads correctly in the comma-separated line as it stands.
- **Alternatives considered:** leaving an undated source blank, which is the behaviour this replaces and which cannot be distinguished from an unrecorded date; printing the access date alone with no marker, refused for the same reason; wording it as "no publication date recorded", refused as above; marking pinned sources "pinned at &lt;commit&gt;", refused because several titles already say it.
- **Decided by:** the maintainer, who stated the rule twice, approved this as its own change, and asked for the six to be dated before it shipped; the wording, the pinned exclusion and the test are an assistant's under that decision.





### D273 — A proposal id is spelled the way its own project spells it (2026-12-21)

**Decision:** `aip-137`, unpadded, because Aptos writes `aip: 137` in the
document's frontmatter, `AIP-137` in its title and `aip-137-…` in its filename.
`STANDARD_ID` gained `aip-\d+` for it; it had no pattern for an AIP at all, so
the row would have been rejected whatever its id.

**Why:** the site follows upstream's own spelling rather than imposing one.
Cardano pads (`CIP-0206`, `CPS-0027`) because Cardano pads. Our `cap-0087` pads
an id whose document is called "CAP-87", which is ours rather than upstream's,
and is the mistake this decision avoids repeating.

**Alternatives considered:** pad to four digits for a uniform look across the
standards list (rejected: it makes our citation differ from the document's own
name, which is what a reader searches for).

**Decided by:** a seat's default the maintainer's orchestrator accepted.

**Known gap:** `EIP-8355` on SKALE's row and `KIP-16` on Kaia's are still plain
text with no standards row, and `kip-` is also missing from `STANDARD_ID`.

### D274 — Live means available by the provider's own code; use has to be shown separately (2026-12-21)

**Decision:** Aptos' accounts layer is `live`, not `partly-live` or
`production`, on the day its mainnet feature flag came on.

**Why:** the flag is on and the code is in the framework, so the capability is
available — that is what `live` says. `partly-live` is "in real use, but
limited" and `production` needs proof of use beyond the provider's own
announcement, and neither could be shown three hours after activation. The
indexer query that would have looked for real signatures timed out and then hit
a rate limit, and AIP-137's own milestone list still leaves CLI support,
indexer support and documentation unticked.

**What the row deliberately does not say.** It does not state that no use was
found. The search that would justify that sentence did not run, and an absence
claim needs a search that completed, not one that failed.

**Alternatives considered:** `partly-live` on the grounds that tooling is
behind the flag (rejected: that describes the tooling, not the level, and the
unticked milestones are already in the row).

**Decided by:** a seat's default the maintainer's orchestrator accepted.

### D275 — A scheme is listed when a network can use it, not when the code defines it (2026-12-21)

**Decision:** `ml-dsa` stays out of Aptos' `schemes` while its feature flag is
off. aptos-core defines `ML_DSA_44_SIGNATURE = 133`, added on 17 December 2026,
and flag 133 reads disabled on mainnet, testnet and devnet alike. No AIP
proposes it. The row names it in prose instead.

**Why:** `schemes` drives what the site says a chain can do, and a reader filters
on it. A scheme defined in a framework but switched off everywhere is a plan at
most, and listing it would put Aptos in the ML-DSA set beside chains that
actually sign with it.

**Alternatives considered:** list it with a qualifier in the text (rejected: the
filter has no qualifier, so the qualifier would not reach the reader who used
it).

**Decided by:** a seat's default the maintainer's orchestrator accepted. The
same reasoning took SLH-DSA out of Bittensor's schemes on the same day, where
the release supports it and mainnet does not use it.

### D272 — Cardano's post-quantum work is placed outside every scheduled hard fork, and that is not a downgrade (2026-12-21)

**Decision:** the Cardano row keeps both layers at Planned, and both notes
record where the work sits: "In research" on the Cardano Foundation's roadmap,
and "Wishlist / Future Consideration" on Intersect's Dijkstra hard-fork plan,
assigned to no scheduled fork.

Three note-level changes went with it: CPS-0027 joins the accounts note as the
problem statement CIP-0206 answers; "CPS-0030 merged" becomes "merged, with its
own status still Open and no solution proposed in it"; and both notes carry the
placement.

**Why the level does not move.** Planned is defined on this site as "on a
roadmap or in a proposal". It does not require the work to sit inside a named or
scheduled upgrade, and CIP-0206 is a proposal.

**Why the wishlist row is not evidence of a decision.** Intersect's page shows
post-quantum work once, as its last row, with "(no CIP yet)" where the rows
above it link to CIP pull requests. That row was written in the page's first
commit of 2026-07-22 and never edited, so it predates CIP-0206 (created
2026-10-15), the November ML-DSA KES proposal and the 9 December roadmap. The
"(no CIP yet)" cell is itself the evidence of age.

**How the page's date was established.** It shows none: no byline, no structured
date, and an empty "last updated" slot. The served copy carries a 2026-12-07
`last-modified` header, which is a site rebuild, not a revision. The content
date comes from the commit history of the file the page's own "Edit this page"
link targets.

**Alternatives considered:** lower one or both cells on the wishlist placement
(rejected: the placement is a scheduling status, and the Foundation publishes
the rule that work moves into a fork's changes once a plan schedules one);
record nothing (rejected: the placement is true, sourced and useful to a reader
judging how near this is).

**Still open:** the accounts note cites CIP-0197 without a status qualifier
while qualifying CIP-0206 as Proposed, and CIP-0197 appears to be unmerged
upstream. Adding that as a published claim needs its own citation, so it is
held rather than written.

**Decided by:** an assistant default the maintainer accepted, from the two pages
the maintainer supplied.

### D265 — Four of seven post-quantum sources of 19-21 December were recorded as nothing, and why (2026-12-21)

- **Decision:** of seven sources triaged on 21 December 2026, three changed rows and four were deliberately recorded nowhere.
  - **An individual's recap of Ethereum's `orb-devnet-0` is nothing**, because the devnet it describes is already recorded from its own explorer and the Ethereum Foundation's update page. A second-hand account of a source the site already holds adds a citation, not a fact.
  - **An individual's recap of Solana's edgenet testnet is nothing as a source**, although several of its claims would be new: post-quantum signing live with ML-DSA-44, 430,000 post-quantum transactions, 8 kB transactions confirming in 120-150 ms, and swaps on two named exchanges. None is published by Solana or by the teams named, so none is citable; the one claim the Solana Foundation does make itself, a Squads post-quantum multisig shipped on mainnet in December, is recorded from the Foundation instead.
  - **IBM's 2026 quantum year-in-review is nothing.** Its concrete items are already recorded (Nighthawk r2, the DARPA Quantum Benchmarking Initiative stage, the Starling and Blue Jay targets), and what is new is commercial rather than cryptographic: a $30bn revenue projection, a foundry investment, and an acquisition. A revenue forecast is not a capability date.
  - **Sherlock's Onchain Post-Quantum Playbook is nothing.** The page states its own currency ("events through December 10, 2026"), so it is not undated, but the playbook itself is behind a form asking for a work email and a website, which this site does not submit. What the landing page shows is a milestone list copied from the chains' own announcements, and it is already stale: it gives Solana 31 March 2027, which Solana moved to February on 17 December. An aggregated list is not a source, and the guidance category holds regulators and standards bodies, not vendors.
- **Why:** the site's rule is that a row states what a project published about itself. Commentary, a recap and a vendor's own marketing each fail that test in a different way, and recording them would put a citation where there is no new published fact.
- **Alternatives considered:** citing the edgenet recap for the testnet numbers, refused because no primary source states them; adding Sherlock to the other-trackers list on the About page, not taken because its page is a lead form rather than a tracker a reader can check; filing the playbook's permit-token figure, refused because the page attributes it to an Ethereum Research post this site has not read.
- **Decided by:** assistant, under the project's source policy, in the triage the maintainer asked for.

### D266 — Solana's consensus safety and Algorand's ML-DSA, and what each rests on (2026-12-21)

- **Decision:** three of the seven sources changed rows, and each is cited to the project rather than to the post that pointed at it.
  - **Solana's consensus cell names two steps instead of one.** SIMD-0772, an opt-in post-quantum finality signal over Alpenglow, is targeted for February 2027, about nine months earlier than the consensus date the row carried; Quantumglow, which replaces the consensus cryptography itself, stays at end 2027. Both remain Planned, so no level moves.
  - **The source is the Solana Foundation's article of 17 December, not the X post of 20 December that advertised it.** The post is the project's own account, so it would have been citable, but it is a trailer for an article that says more.
  - **The row now reports SIMD-0772 from the proposal.** An earlier entry recorded that Anza had named the proposal and that this site had not read it. It has now been read: it is Draft, created 16 October and opened as a pull request on 16 December, its three feature keys unassigned, and it says in its own words that it addresses finality safety only and guarantees neither liveness nor that the scheduled leader produced the block. The Foundation's summary, that a finalised block cannot be reverted even if elliptic-curve cryptography is broken, is narrower than it sounds: the guarantee is opt-in and rests on at least 60 per cent of admitted stake signing in two consecutive epochs.
  - **Algorand's row gains ML-DSA on the strength of an X post alone.** The project's own account said on 19 December that native ML-DSA accounts and Falcon-512 support are coming "early next year". No post on the Algorand blog carries it, and the post itself says only that more will follow, so the row says that and names no parameter set, release or month.
  - **Falcon-512 moved from end 2026 to 2027 in the same sentence that recorded the roadmap's date**, because the roadmap and the announcement disagree and both are Algorand's. The row gives both and says which is later, rather than replacing one with the other.
- **Why:** a project's own account is a source for its own protocol, but a post that links an article is weaker than the article. Where a project's announcement and its own roadmap give different dates, naming both is what lets a reader see the slip.
- **Alternatives considered:** waiting for an Algorand blog post before recording ML-DSA, refused because the account is the project and the claim is about its own network; moving the Solana consensus level off Planned, which nothing supports, since SIMD-0772 is a Draft proposal with no feature key; repeating the Foundation's "cannot be reverted" without the proposal's own limits, refused as the stronger claim of the two.
- **Decided by:** assistant, under the project's source policy, in the triage the maintainer asked for.


### D267 — A trapped-ion control paper of July 2024 is out of scope, not a reading-list item (2026-12-21)

- **Decision:** arXiv:2407.07694, "Scalable, high-fidelity all-electronic control of trapped-ion qubits" (submitted 10 July 2024, one version only, published as PRX Quantum 6, 040313 in 2025), is recorded nowhere.
- **Why:** it is neither new nor ahead of what the site already holds. Its headline figures are 99.99916% single-qubit and 99.97% two-qubit fidelity on a device controlling up to 10 qubits, while the quantum page already records Quantinuum's Helios at 99.921% two-qubit across all pairs and IBM's Nighthawk r2 at 120 qubits. Printing a 10-qubit result beside those would invite a comparison the paper does not support.
- **The site has no reading list to put it on.** The Learn section is seven written lessons, not an extensible list of papers, so a paper either earns a place in the quantum page's progress or targets, or it is not recorded. This one does neither: it reports control engineering, not a logical-qubit or error-rate milestone.
- **Alternatives considered:** adding it to the `trapped-ion-qubit` glossary entry, refused because the entry's purpose is the current state of the art and this result is two years old; adding it to the quantum page's progress list, refused because that list is dated findings that move the capability estimate, which this does not.
- **Decided by:** assistant; the maintainer asked whether the paper's age and version history made it news, and it does not.

### D268 — A chain's level is read from the chain, not from its announcement (2026-12-21)

**Decision:** where a claim can be checked on the chain itself, the level and the
cell text are built from what the chain says, and the announcement is cited only
for what it adds.

Bittensor's consensus cell read "No published plan; validator and session keys
are classical (searched 2026-12-09)". It was corrected to `live` after all twenty
mainnet authorities were found to hold ML-DSA-44 keys, with every block from
9,745,229 on 17 December 2026 carrying a post-quantum seal.

**Status:** the cutover detail in this entry is wrong. It was later read as mixed
for at least 44 blocks, about nine minutes, not three: the earliest post-quantum
seal found is 9,745,185 and the last classical seal 9,745,228, over 71 blocks
sampled on 21 December 2026. The block from which every block carries a
post-quantum seal, 9,745,229, is unchanged. See [D288](#d288--bittensors-consensus-layer-moves-to-production-2026-12-21).

The evidence is the chain: authority entries carrying scheme id 2 with a
1312-byte key, a length unique to ML-DSA-44 among the four schemes the release
supports, and block seals of 2,421 bytes where 64-byte seals used to be, which is
one tag byte plus that scheme's signature.

**Why:** the announcement and the chain disagreed, and the announcement was the
less accurate of the two. Its "fully quantum-resistant" claim is contradicted by
the project's own guide, which says wallets stay classical by default. A cell
built from the announcement would have been wrong in a new way rather than
right.

Two claims are deliberately absent from the row. "Fully quantum-resistant" is
not stated, for the reason above. Governance is recorded as unconfirmed rather
than repeated or denied: the root key held no post-quantum binding when read.

SLH-DSA is supported by the release but nothing on mainnet uses it, so the row
does not list it as a scheme.

**A limit of the evidence, recorded because it bounds the claim:** the public
endpoint is not an archive node, so the cutover date rests on block headers and
their timestamps, not on historical authority state.

**Alternatives considered:** keep the dated absence until the project published
more (rejected: the absence was false, not merely old); take the announcement's
wording (rejected: it overstates what the chain does).

**Decided by:** an assistant default the maintainer accepted. The dated-absence
convention of D259 held and still went stale within hours — the search date was
9 December and the change merged at 19:27 UTC the same day — which is an
argument for re-reading `none` on chains that are visibly moving, not against
dating absences.

### D276 — "Not stated" cites the source that was read (2026-12-21)

**Decision:** an `old_keys` statement of `"Not stated"` carries at least one
reference, like any other. The rule of plan #71 D15, which refused a reference
here, is amended; three rows gained a citation (NEAR, Algorand, Flare).

**Why:** the `legacy_keys` field added the same day requires a citation on the
identical phrase, so one row could show "Not stated" twice, a few items apart,
under opposite rules. A source read and found silent is evidence. Without the
citation a reader cannot tell it from a row nobody looked at, which is the
distinction the whole field exists to draw.

**Alternatives considered:** merging the two fields into one, which would have
removed the contradiction by removing the distinction between what a published
plan says about keys nobody moves and what a migration does to the key of an
account that moves; and leaving both rules as they were, which keeps two
conventions for one phrase with nothing recorded to explain why.

**Status:** amends plan #71 D15 on this point only. D15 otherwise stands:
`old_keys` still belongs to a path, and a path still has to carry one.

**Decided by:** the maintainer, in interview, on an assistant's recommendation.
The contradiction was found by reading the checker, not by the survey that
created it.

### D278 — Where a project's documentation and its roadmap disagree about today, the documentation wins (2026-12-21)

**Decision:** when a project's reference documentation and its roadmap or
marketing describe a different present, the row follows the documentation and
says the roadmap slipped, rather than repeating the promise.

**Why:** a roadmap states intent and ages without being corrected; documentation
describes what the software does and is fixed when it is wrong. Algorand's June
2026 roadmap promised native post-quantum multisig by the end of 2026, a
November article wrote of hybrid accounts as already delivered, and the
developer documentation says plainly that multisig accounts remain Ed25519-only
by design. Algorand's own post of 18 December 2026 put both back under "Our
roadmap", settling it the documentation's way.

**What the row says instead of the promise.** That the capability is not there
today, what the documentation gives as the limitation, and that the earlier date
has moved — naming both dates, so a reader can see the slip rather than infer it.

**Alternatives considered:** following the most recent source whatever its kind,
refused because a marketing page is often the most recent; and reporting the
disagreement without resolving it, refused because the question "does this exist
today" has an answer.

**Decided by:** a seat's finding, accepted as a default.

### D279 — A project's newsletter is an official roadmap source (2026-12-21)

**Decision:** a project's own newsletter counts as an official source for its
roadmap, and supersedes an older dated roadmap page where the two conflict.

**Why:** Algorand's *PQ Matters* newsletter of 10 December 2026 carried the
network's ML-DSA plans nine days before the account post the row had been built
on, in far more detail, and superseded every date in a roadmap page whose
end-2026 targets had already lapsed. A row that cites only the standing roadmap
page will go stale in exactly the way that page does.

**What it does not change.** The kind stays `official` and the two dates still
apply, the newsletter's own publication date and the date it was read. A
newsletter is not evidence of what a network does, only of what the project says
it plans; D274 still governs what a level may be read from.

**Alternatives considered:** treating a newsletter as media, refused because the
publisher is the project itself; and preferring the standing roadmap page as the
canonical statement, refused because it had lapsed without being corrected.

**Decided by:** a seat's finding, accepted as a default.


### D305 — The Algorithms intro gives the candidate count with its date, and narrows "uses" to production (2026-12-22)

**Decision:** the Algorithms intro no longer says "NIST's nine additional
signature candidates ... no project on this site uses one". It gives nine
advancing in May 2026 and eight remaining after the HAWK withdrawal of 29 July
2026, and it says no project runs one **in production**, naming the XRP Ledger's
reported UOV test on AlphaNet.

**Why:** both halves of the old sentence contradicted the site's own data. The
timeline records the HAWK team's withdrawal and "eight candidates remain", and
its 9 December 2026 entry records the XRP Ledger testing ML-DSA-44, UOV and
Falcon on AlphaNet.

**Why the counts are both kept:** a count without its date goes stale silently,
which is how "nine" survived five months past the withdrawal. Giving the figure
each source published, with the date it was published, is what the source rule
asks for elsewhere.

**What the narrowing does and does not claim:** the UOV test rests on a media
report of 9 December 2026, not on a statement by Ripple or the XRP Ledger. A
search of the projects' own channels on 22 December 2026 found no post-quantum
plan published between 4 and 22 December, so the sentence says "was reported to
have tested" and nothing stronger.

**Alternatives considered:** dropping the claim about use altogether, refused
because the comparison with the standardised schemes is the reason the sentence
is there; and adding a UOV entry to the Algorithms page, which is a separate
scope question left to the maintainer.

**Decided by:** an assistant default on a seat's reading of a review finding
(O74 algorithms review, §2 #1), checked against the timeline data. Not yet
accepted by the maintainer.

### D307 — Rejected: the claim that IR 8547 treats 112-bit algorithms differently from 128-bit ones (2026-12-22)

- **Decision:** the finding is rejected and nothing on the site states it. The `nist` row's deadline cell keeps the form it already had, "classical public-key cryptography deprecated after 2030, disallowed after 2035", which is what NIST IR 8547 says.
- **The finding, and why it is false.** Two reviews on the same day, the Guidance review and the quantum page's, proposed adding that IR 8547 deprecates 112-bit algorithms after 2030 and disallows 128-bit ones after 2035. Both trace to the same December 2026 media piece. IR 8547's Table 2 (digital signatures) and Table 4 (key establishment) give every family the same transition, "deprecated after 2030 / disallowed after 2035", at ECDSA "≥ 112 bits of classical security strength", EdDSA "≥ 128 bits", RSA "≥ 112 bits", and DH and MQV "≥ 112 bits". The bits column states which parameter sets each row covers, not a different timeline.
- **The distinction is what IR 8547 removed, not what it introduced.** The text under Table 2 says SP 800-57 Part 1 "had projected that NIST would disallow public-key schemes that provide 112 bits of security on January 1, 2031. However, based on the need to migrate to quantum-resistant algorithms during this time frame, NIST will instead deprecate all quantum-vulnerable digital signature algorithms after 2030 and disallow their use under NIST standards and guidelines after 2035." So printing the distinction would have stated as a NIST rule the one date NIST withdrew, and would have made a correct cell wrong.
- **The nuance that is real stays where it already lives.** IR 8547 adds that for US federal high value assets and high impact systems the continued use of the deprecated algorithms is further constrained by the earlier EO 14412 and M-26-15 deadlines. That fact is in the `us-federal` row, and is not repeated on the NIST row or the quantum page ([D45](#d45--coinbase-in-both-categories-2026-12-11)).
- **Why this is written down rather than only corrected.** The claim reached two reviews and the seat briefs built from them, so the next reader of either will meet it twice. The entry exists so that it is not re-proposed a third time.
- **Decided by:** assistant, under delegated authority, from NIST IR 8547 (final, 27 October 2026) read directly; confirmed by the run's orchestrator, which verified the claim had reached no page.

### D311 — USDC's contract is cited at a pinned commit, because Sourcify has no copy and Blockscout's is a stub (2026-12-22)

**Decision:** ST-0013 cites `circlefin/stablecoin-evm` at commit `fc85788`, not an explorer page. D159's
order still holds and this is the case it did not foresee: Sourcify answers 404 for the implementation
the USDC proxy points at, and the Blockscout verification for that address is a `StubContract.sol` built
with a different compiler, so a reader following it would see the wrong code.

**Why:** the facts the Circle row now states are facts about the source, so the source is what to cite,
and a commit cannot drift. The pinned files were checked line by line against the implementation the
proxy points at, which differs from them only in its copyright header; the implementation address itself
was read from the proxy's storage slot on a public node at block 26,686,840, as D159 asks.

**Alternatives considered:** an Etherscan link, which holds the right verified source but is refused by
D159 and by `tests/test_hardware_rows.py` wherever another route exists; the Blockscout page, rejected
because its verified source is not this contract; citing nothing, which would leave the permit gap
unsourced under D284.

**Decided by:** a seat applying the page review's assessment. The review had cited three links on
`master`, one of them a fork mirror.

### D312 — Findings of the stablecoins review left out, and why (2026-12-22)

**Decision:** from the review of the Stablecoin issuers page, these findings are not applied:

- **Five new columns** (Chains count, Upgradeable token contract?, Accepts ERC-1271?, Commitments, Last
  searched). Columns are code, not data: `EXTRA_COLUMNS` holds exactly `country` and `customer-action`.
  The upgradeability and ERC-1271 questions are good and are now details on the Circle row instead. "Last
  searched" already exists as each row's `as_of`. **Commitments is refused outright**, on the reasoning
  of [D310](#d310--who-can-upgrade-a-smart-account-is-prose-in-its-row-not-a-column-or-a-layer-2026-12-22):
  a column sits beside the level column and is read as a grade, and a signature naming no scheme, date or
  path is exactly the over-counting the first gap exists to prevent.
- **A "Signatures today" cell written as prose.** The field is a validated list of algorithm ids; the
  prose goes in `params`.
- **The key-role split as a column.** The six roles the review identifies are a real advance on treating
  an issuer as one key set, and they are now in Circle's `params` and details. `path` and `old_keys` are
  unavailable here: `PATH_CATEGORIES` holds `chains` alone.
- **Filling Sky's and First Digital's details.** The review's Sky content is self-flagged as unconfirmed,
  so filling it would invent content to close a hole. Sky does have citable material (DAI/USDS `permit`,
  SkyLink) and is a sourcing pass of its own.
- **USDD at `research`.** D61 reserves that level for the project's own proof of concept. A signature on
  a statement that names no scheme, date or path is not one, and the precedent the review cites runs the
  other way: both software-wallet rows citing the same statement sit at `none`.
- **Ripple's two new facts**, which rest on a tracker and on DefiLlama. The project never copies another
  tracker, and the "2028" they carry is already on the page from Ripple's own roadmap. That the row says
  nothing about RLUSD on Ethereum is a real gap and a pass of its own.
- **Restating the Solana working-group membership of Circle and Tether.** The Solana row on Blockchains
  already names both, so under [D45](#d45--coinbase-in-both-categories-2026-12-11) neither stablecoin row
  repeats it. Paxos, whom that row does not name, is stated here.

**Why:** the review is better sourced than its siblings where it went to the contract, and its reading of
that contract is right. Its failure is referencing: seven of its twenty-three references duplicate or
downgrade something this repository already holds, five are aggregators or directories, and none carries
an access date. Writing the reasons down is what stops the same findings arriving again from the same
report.

**Decided by:** a seat applying the review's assessment, as an assistant default. The ordering of what to
take and what to drop is the assessment's.

### D317 — A competing tracker is cited for its own author's plans, never for its assessments (2026-12-22)

**Decision:** Alchemy's post-quantum readiness page is cited for Alchemy's own five steps and nothing
else. No chain assessment, stage score or count is taken from it, and its reference says it is Alchemy's
own tracker and carries the page's own words, "a curated snapshot as of Dec 15, 2026". The rule is
general: where a source is both a project's own statement and a tracker of other projects, only the first
half is citable here.

**Why:** the page is this site's nearest equivalent — per-chain stage scores, TVL, a methodology section
and a snapshot date — so taking its chain readings would be building rows from another tracker, which
this site does not do. But Alchemy writing about Alchemy is a primary source, and refusing it for the
company itself would lose the only published statement there is of what Alchemy's smart accounts are
doing.

The distinction also matters for the date. A snapshot page's claims about other projects go stale on the
snapshot date; its claims about its own author are current until the page changes. Carrying both dates in
the reference, the snapshot's and the access date, is what lets a later reader tell which kind of claim
is being read.

**Alternatives considered:** not citing the page at all, which was the first instinct after a sibling seat
reported a deprecation notice on it; the report turned out to be wrong — the page carries no deprecation
notice, and the only "deprecate" string on it is a milestone in Alchemy's own algorithm-deprecation
timeline — but the tracker objection it led to is the real one and survives.

**Decided by:** an assistant default in an assessment of the Smart-contract wallets review, applied by a
seat.

### D320 — A standard's own author line is published text, so a reference may name it (2026-12-22)

**Decision:** a reference to an EIP or ERC may name the proposal's authors in `publisher`, in the form
`Ethereum (<author>)`. The site's rule against naming a private individual does not reach a document's own
published byline. Nothing changes: `CH-0231` and `CH-0232` keep "Ethereum (Manu Nalepa)", and the other
nine draft references keep their author names.

**Why:** the rule protects people who did not publish under their name, not an authorship credit the author
placed in the document to be cited. An ERC's `author:` front matter is part of the standard's text, served
at `ercs.ethereum.org`, and it is what tells one draft from another and leads to the Ethereum Magicians
thread.

**Scale, which is what settled it.** Of 1,914 references, **40 name an identifiable individual** in
`publisher` — 36 as a parenthetical after an organisation, 4 as a bare personal name (`AL-0094`, `TE-0011`,
`TL-0015`, `TL-0086`) — and three more name the pseudonym "conduition". **At least 12 titles** name
individuals, almost all academic author lists. Reading the rule to cover bylines would strike about fifty
references, including every paper citation, not fix two.

**The convention is settled and consistent, which is why this is a question and not an oversight.** Eleven
references use `Ethereum (<author>)` for post-quantum **draft** EIPs and ERCs, where the author
distinguishes one draft from another: `CH-0138`, `CH-0142`, `CH-0143`, `CH-0144`, `CH-0230`, `CH-0231`,
`CH-0232`, `CH-1008`, `CH-1048`, `SK-0101`, `TL-0066`. Twelve use `Ethereum Improvement Proposals` for
established EIPs cited without an author, among them `AL-0029`, `AL-0090`, `TE-0013`, `TL-0090`, `TL-0092`
and `TL-0100`. `data/standards.json` is separate again and names no one, giving every ERC `"body":
"Ethereum"`.

**If this is ever reversed, the substitute is `Ethereum Improvement Proposals`, not `Ethereum
Foundation`.** The Foundation does not publish ERCs; the editors do, under the `ethereum/ERCs` repository,
and the site already uses "Ethereum Foundation" for genuine Foundation output such as `CH-0141` and
`TL-0087`. Reusing it for a proposal would blur a distinction the data currently keeps. A reversal would
also have to apply to all eleven references, not to the one that prompted the question.

**Alternatives considered:** replacing the names with "Ethereum Improvement Proposals", which is accurate
and already in use, and was rejected because the rule does not require it; and "Ethereum Foundation",
rejected as wrong for the reason above.

**Decided by:** the maintainer, on a seat's recommendation, after a seat flagged `CH-0231` as a possible
breach of the rule and the count showed an established convention rather than a lapse. The remaining
inconsistency is one of style, not privacy: the parenthetical varies between full names (`CH-0231`),
surnames (`CH-0138`) and surnames with "et al." (`CH-0143`). No convention was imposed on that.

### D323 — No leanSPHINCS figure is taken from ERC-8373's profile extension (2026-12-22)

**Decision:** the site takes no parameter, key size, signature size or gas figure from the `lean_sphincs.v1`
profile extension proposed for ERC-8373. The site's leanSPHINCS figures keep coming from the leanSPHINCS
repositories and from the verifiers that vendor them, each pinned at its own commit.

**Why:** the profile pins 16-byte hash values — a 32-byte key laid out `PK.seed ‖ PK.root`, 16 bytes each —
with a signature its own text calls provisional at about 7.7 KB, and its registry row's status is "tracking
a draft". That is the generation before `ethereum/lean-sphincs` moved to 20-byte hashes on 14 December 2026,
and its signature size matches neither figure this site holds. Taking a figure from it would put a
superseded hash size behind a citation to a document created in August and still being amended.

**What the site holds instead, and why both entries are right.** The current set is 159 bits at 20-byte hash
values with a 6,772-byte signature, from Safe's vendored verifier at commit `28e8f927` (`SA-0021`). The
earlier set, a 36-byte public key and a 5,646-byte signature at 21,200 gas, is EIP-8141's protocol verifier
as of 11 December 2026 (`CH-0143`, `CH-0160`, `PL-0004`). "Superseded" belongs to the leanSPHINCS
*repository* parameters, not to EIP-8141's verifier, and the two entries are not in conflict.

**That distinction was checked, not assumed.** A draft ERC's own devnet runs of 15 and 16 December 2026
measured the EIP-8141 leanSPHINCS proof frame at 5,746 octets for 21,300 gas, which is this site's
5,646-byte signature plus a 36-byte key plus frame overhead, at this site's 21,200 gas price. So the
EIP-8141 figures were corroborated a day after the repository change rather than left stale by it.

**The general rule this confirms:** a leanSPHINCS figure on this site always names its source and commit,
because there is no single answer to "how large is a leanSPHINCS signature". Three sizes were in circulation
on the day this was written, and only the pin tells them apart.

**Alternatives considered:** citing the profile as a third, separately dated parameter set, so the site shows
that the question has no single answer; it was judged better as prose on the algorithms side than as a
figure, and was not written. Rejected outright: using it as a current figure.

**Decided by:** an assistant recommendation in an assessment of six post-quantum ERC pull requests, accepted
by the run's orchestrator. D61 governs the wider point — a draft proposal one author is still amending is
not work the project has taken up.


### D329 — A curve change between pairing-based families is not a post-quantum plan (2026-12-22)

**Decision:** RAILGUN keeps `none` on both layers, and the privacy-protocols count stays 8 of 9 with no
published post-quantum plan. The reported move from BN254 to the BLS12 family goes into the row as what it
is, and the reported modular v3 goes into the details as an architecture note.

**Why:** BLS12 curves are pairing-based, so the move changes which curve the proofs rest on and not whether
they survive a quantum attacker. "v3 will be modular, so hash-based schemes and STARKs can be added later"
names no scheme, no parameter set, no timeline and no cost; it says the door is left open, which is not a
plan to walk through it.

**What the row says about the evidence**, since none of it is RAILGUN's own text:

- two outlets reported it on 17 December 2026, and they do not agree on whether the move belongs to v2 or
  to v3 development;
- the RAIL staker vote had not been held, and is reported only as expected "in the coming weeks";
- RAILGUN's own post could not be read: its site serves no readable news page, and the X account the
  reports point to describes itself as "RAILGUN Community Education & News Account. (not devs.)".

**No figure is attached to the curve change.** [D284](#d284--the-bn254-warning-states-a-conclusion-and-no-argument-2026-12-21)
governs BN254, and a move between two pairing-friendly families is not a security claim, so the row carries
no bit figure for either curve.

**Alternatives considered:** `planned`, rejected because a plan on this site names what it will use; leaving
the reports out, rejected because the row would then say nothing about a change its sources report, and the
next reader would look for it.

**Decided by:** the maintainer.

### D330 — A company channel is the organisation speaking; a personal account needs corroboration (2026-12-23)

**Decision:** A post on an organisation's own channel counts as that organisation's published statement,
whatever the medium: its blog, its documentation, its repository, or its own X, Mastodon or LinkedIn
account. A post by a founder, an executive or an employee on a personal account does not, on its own. It
needs corroboration from a channel the organisation controls before a level moves on it.

**Why:** The question a level answers is whether the project has published a plan, not whether the plan
reached a particular kind of page. A chain that posts its roadmap as an X article and nowhere else has
published it. A founder writing under their own name may be speaking for the company or thinking aloud,
and the reader cannot tell which; requiring a second, company-controlled source is how that uncertainty
stays out of the level.

**What this settles, which had never been written down:**

- Celo's own account counts, and Aptos Labs' CTO article does not on its own;
- the Avalanche row has relied on this rule since it was written, citing a founder's X post, without the
  rule existing;
- the Internet Computer row stays `none`: DFINITY's founder published "PQAI on the Internet Computer" on
  a personal account on 18 December 2026 and no DFINITY channel carried it. The row says what was
  published and why it is not the organisation speaking.

**A biography clause disclaiming the employer settles the question on its own** (added 2026-12-23). The
Aptos article is on an account whose own biography reads "CTO @aptoslabs ... Spicy tweets are my own".
That is the account stating, in its own words, that it does not speak for the company, which is stronger
evidence than the handle. A seat meeting such a clause may stop there: no level moves on that post until
a channel the organisation controls carries the same thing.

**Aptos was checked against this rule and failed it** (2026-12-23). aptoslabs.com's sitemap lists 24 pages
and none contains "quantum"; aptosfoundation.org now redirects to aptosnetwork.com, whose home page and
news path carry nothing post-quantum; and the AIP repository holds no post-quantum consensus proposal.
So Aptos and the Internet Computer are in the same evidential position — a staged plan published by a
named executive on a personal account, with no organisational channel behind it — and both consensus
cells stay `none`. A rule that let one of them move and not the other would mean nothing a day after it
was written.

**A repost, a quote or a like does not corroborate, whoever owns the account** (added 2026-12-24).
Corroboration means the organisation stating the substance on a channel it controls. Amplification is not
a statement: it carries someone else's words without adopting them, and so it leaves untouched the very
question this rule exists to answer.

That question is whether the organisation is speaking. A reader cannot tell from a founder's post whether
the founder speaks for the company, and a repost of that post does not resolve it — not from an ecosystem
account, not from a company account, not from any account. What resolves it is the organisation saying the
thing itself.

**Status:** superseded for the organisation's main official account only by [D460](#d460--a-repost-or-quote-by-an-organisations-main-official-account-corroborates-a-personal-post-the-internet-computers-consensus-moves-to-planned-and-its-tls-transport-to-partly-live-2026-12-29) (2026-12-29): a repost or quote there corroborates. For every other account this clause stands.

**Designation is not control.** The gap was found while re-searching Arweave on 23 December 2026 (D365):
@ArweaveTeam, the handle in Arweave's own repository README, is dormant and its biography points readers to
@ArweaveEco, which carried two reposts of the founder's posts. A project pointing at an account does not
make that account the project's voice, and most projects have several accounts of unclear standing, so this
distinction is the part worth having written down.

**A row that rests on a company channel says so**, because a reader who looks for a blog post will not
find one. Where the only source is an X article, the row says that too.

**Alternatives considered:** counting any post by a named employee, rejected because it makes a level turn
on who an author works for rather than on what the project has committed to; requiring a blog or a
repository and discounting social accounts, rejected because several chains publish nowhere else, and the
rule would record an absence that is not there.

**Decided by:** the maintainer.

### D331 — An absence check reads the project's own blog and its own X account before it reports nothing (2026-12-23)

**Decision:** Before a Chains row says that no post-quantum plan was found, the search must have read the
project's own blog or news page and its own X or equivalent account, and the row's wording must say which
stops were made. A search that read only documentation, a repository and a website may not support a
"no plan found" sentence.

**Why:** Eight rows said "no plan found" on a day when the plan already existed, and in each case the plan
was on a channel the search had not opened. The failure was not judgement but coverage, so the fix belongs
to the search's stops rather than to the level rules.

**Which rows were wrong when written, and why the changelog records them as fixes:** Filecoin,
QANplatform, Celo, Mantle, Aster, SKALE, Fraxtal and Pharos. Each said no plan was found on a date after
the plan was published, which is a false statement about the world and not a level that has since moved.

**This decision adds no rule to any instructions file.** It records what an absence check in this category
must cover; whether it becomes a repository-wide instruction is the maintainer's to decide.

**Alternatives considered:** keeping the rows at `none` until a non-social source appears, rejected by
[D330](#d330--a-company-channel-is-the-organisation-speaking-a-personal-account-needs-corroboration-2026-12-23);
re-dating the rows without saying they were wrong, rejected because a reader who saw the old sentence
deserves to learn that it was wrong and not merely old.

**Decided by:** the maintainer.

### D336 — A claim sourced only to its authors' summary of the objections cites the objections too (2026-12-23)

**Decision:** the Bitcoin row's sentence that the Tripwire and the expected disabling of the
elliptic-curve path were dropped after push-back now cites the thread where that push-back was argued
(`CH-1089`, Delving Bitcoin 3485), beside the Waystone post that announced the drop (`CH-0995`). The same
citation was added to the `bitcoin-pq-output-proposals` diagram, which carried the same sentence.

**Why:** the sentence was not unsourced. `CH-0995` is the authors' own post and says "We received a lot of
push-back on this approach" in their own words. But that was the only source for it, so a reader had the
authors' summary of the objections and nothing to check it against.

**What the thread holds:** it was opened on 10 December 2026 by one of the proposal's authors to set out
why the Tripwire existed, ran to 109 posts of objections from wallet developers and Bitcoin Core
contributors, and on 17 December the same author posted in it: "We have dropped expected disabling from
our latest proposal, see Waystone". The push-back and the drop are therefore both recorded in one primary
thread.

**The row's account of the Tripwire was not expanded.** Two further sources were read and deliberately
left uncited: Delving Bitcoin 3288, "Separate leaf types for ECC and PQC scripts" (6 December 2026), and
the Tripwire BIP draft posted to the bitcoindev list on 5 December 2026. Both are background on how the
Tripwire was designed, and citing either would mean adding row text about a mechanism that has been
dropped.

**Alternatives considered:** citing a single post of the thread rather than the thread, rejected because
the objections are spread over it and no one post carries them; adding the two background sources as
well, rejected for the reason above.

**Decided by:** an assistant default the maintainer accepted.

### D337 — Four supplementary standards enter the registry without a page naming them (2026-12-23)

**Decision:** `data/standards.json` gains `rfc-9802`, `rfc-9881`, `rfc-9909` and
`sp-800-232`. Each was verified at the RFC Editor or at NIST, never from the note that named it.
None is cited by a page today, and none needs row text written to justify it.

**Why:** the registry is the site's list of standards a page may link to, so an entry that no page cites
yet costs nothing and saves the next seat a lookup. The maintainer asked for these four after a survey of
cryptography standards named them and the registry turned out not to carry them.

**What each one is:** RFC 9802 (June 2025) covers HSS and XMSS in X.509, beside the
`rfc-8391` and `rfc-8554` entries the registry already has; RFC 9881 (October 2025) and
RFC 9909 (December 2025) cover ML-DSA and SLH-DSA in X.509; SP 800-232 (August 2025) is NIST's
Ascon-based lightweight cryptography standard.

**SP 800-232 is the odd one and stays odd.** The site has no Ascon content at all, and Ascon is not a
post-quantum signature scheme, so nothing on the site is expected to cite it. It was added on the
maintainer's instruction and no row text was written anywhere to give it a home.

**Alternatives considered:** adding only the three X.509 RFCs, which the tracker's subject matter
reaches, and leaving SP 800-232 out — rejected by the maintainer, who asked for all four.

**Decided by:** the maintainer.

### D340 — Stored RFCs are the text version, except where a figure would be lost (2026-12-23)

**Decision:** An RFC stored in the local document library is the `.txt` version. The PDF is stored instead,
or as well, only for a post-2019 RFC whose text version shows that a figure was dropped.

**Why:** the RFC Editor's PDFs embed their own XML source, so each one raises an `/EmbeddedFile` finding in
the safety review — a known and explained finding, but one that would be recorded dozens of times and say
nothing. The text version avoids it, is smaller and is searchable.

**The exception exists because the format changed in 2019.** Before it, the `.txt` *was* the canonical
document and every figure in it is ASCII art by construction, so nothing can be lost; storing a PDF of such
an RFC would be storing a rendering and calling it the original. After it, RFCs are XML-canonical and authors
may draw a figure as SVG; the convention is to supply an ASCII alternative for the text rendering, but where
none was supplied the text carries a placeholder instead of the figure.

**So the check is per document and cheap:** the dropped figure leaves a detectable marker in the text. Of the
candidates assessed on 2026-12-23, thirty were pre-2019 and twenty-seven post-2019.

**NIST publications are unaffected** and stay PDFs. The embedded-XML finding belongs to the RFC Editor's
toolchain; NIST PDFs carry genuine figures and no embedded source.

**Alternatives considered:** the text version for every RFC, which the maintainer first chose and then
revised on learning that half the candidates could lose a figure; and both formats for all post-2019 RFCs,
rejected as storing each document twice to solve a problem a grep identifies.

**Decided by:** the maintainer, who raised the figure-rendering risk against an assistant's recommendation
of the text version, and settled on the per-document check.

### D341 — A source retired upstream is kept, and the cell is rewritten in the past tense around it (2026-12-23)

**Decision:** World Chain's consensus cell no longer describes its proof system in the present tense.
Upstream removed that system from the source distribution on 14 December 2026, so the cell now says the
dispute games are OP's permissioned games, type 1, says the system of its own was retired on that date, and
describes the retired mechanism as retired, naming the commit it is pinned at. `CH-0606` stays in the
reference file and stays cited.

**Why:** the document the cell rested on, `docs/proof/signing-boundaries.md`, now returns 404 at upstream's
`main`. A seat found the 404 and correctly declined to guess a successor. The pinned citation still
resolves, so nothing on the page was broken — but a cell written in the present tense about code that no
longer exists tells a reader something false, however well it is cited.

**What upstream actually did, established before anything was written:** pull request 1283, merged
14 December 2026, removed the whole `docs/proof/` directory together with the Nitro enclave, the on-chain
`NitroProofVerifier`, the SP1 lanes and the proposer, challenger and defender services. The release notes
for v2.12.0-rc.1 record it as "Removes WIP-1006 from the distribution. The withdrawal helper uses OP
permissioned games (type 1). Existing contracts and respected game types are unchanged." The proposal
itself is now headed "Historical proposal" in the specs.

**Upstream pins the same commit we do.** The historical note points readers at the archived implementation
at commit `edd0e697`, which is the commit `CH-0606` was already pinned to. The project's own archive and
this site's citation are the same bytes, which is the strongest form the evidence can take.

**A retired source is evidence, not a dead link.** `CH-0606`, `CH-0640` and `CH-0641` all cite code that
upstream has deleted, and all three stay: a row once rested on them, and a pinned commit is what makes that
checkable years later. The cell carries the tense; the reference carries the record.

**No level moved.** Accounts and consensus were `none` before and are `none` after, under
[D338](#d338--an-upstream-roadmap-is-not-a-chains-own-plan-ruled-once-for-every-op-stack-row-2026-12-23):
the OP Stack roadmap is not World Chain's plan, and World Chain has published nothing of its own on either
layer. The accounts and consensus search dates move to 23 December because the search was re-run, which is
[D253](#d253--a-dated-absence-may-not-be-republished-without-re-checking-it-2026-12-18)'s requirement.

**Alternatives considered:** softening the cell to "as of 8 December 2026" and reporting the replacement as
unknown, which was the instruction had the successor not been found — not needed, because the release notes
say in terms what replaced it; and deleting `CH-0606`, rejected for the reason above.

**Decided by:** an assistant, applying the orchestrator's instruction for the case where upstream retired
the mechanism.

### D342 — SP 800-57 Part 1 Rev. 5 and SP 800-230 enter the registry, each verified at its CSRC page (2026-12-23)

**Decision:** `data/standards.json` gains `sp-800-57pt1r5` and `sp-800-230`, continuing
[D337](#d337--four-supplementary-standards-enter-the-registry-without-a-page-naming-them-2026-12-23).
Neither is named in prose anywhere on the site, so neither needed a `[[std:…]]` marker.

**Why:** both are cited by references the site already carries — `AL-0083` cites SP 800-57 Part 1 Rev. 5
for its comparable-security-strengths table, and `TL-0104` cites the SP 800-230 draft release — and neither
was in the registry. The maintainer asked for both.

**What each one is, read from its own CSRC publication page:** SP 800-57 Part 1 Rev. 5,
"Recommendation for Key Management: Part 1 – General", published May 2020; SP 800-230,
"Additional SLH-DSA Parameter Sets for Limited Signature Use Cases", published 13 April 2026. Titles were
copied verbatim from the issuer, as [D237](#d237--a-standards-number-may-carry-the-documents-own-title-quoted-2026-12-18)
requires.

**The id carries the edition, because the cited edition is a revision.** SP 800-57 is a three-part series,
and only Part 1 Rev. 5 is cited; `sp-800-52r2` is the precedent for folding the revision into the id rather
than claiming the series. A bare `sp-800-57` would have named three documents and verified none.

**SP 800-230 is only an initial public draft** — comments closed 12 June 2026 and its document history shows
no other edition — and the registry has no field that can say so. Its URL is the `/ipd` landing page, which
says "Draft" on its face. Prose citing it must say "draft" in the sentence, as the existing
`Draft [[std:eip-8141]]` form already does.

**The URL is the CSRC landing page, not the PDF.** The instruction asked for the `nvlpubs.nist.gov` href,
but all nine NIST entries already in the registry point at `csrc.nist.gov/pubs/…`, and the landing page is
also what carries the edition, the date and the document history a later reader needs. Consistency with the
file won.

**Alternatives considered:** naming the first entry `sp-800-57` for the series, rejected above; and putting
"(initial public draft)" into SP 800-230's title, rejected because the title field holds the document's own
title and nothing else.

**Decided by:** the maintainer asked for both standards; an assistant chose the ids, the URLs and the
edition, as recorded above.

### D345 — An author is named; a person whose post is the evidence is described by role (2026-12-23)

**Decision:** a person cited as the **author** of a public document is named — in a reference field or in
site prose alike. A person whose post is being used as **evidence** of a fact about a project is described
by role instead — "DFINITY's founder", "Aptos Labs' chief technology officer" — and not named.

**This entry was widened the same day it was written.** It first governed reference fields only. The
maintainer extended it to site prose within hours, on the Bitcoin case below, so the rule is one rule and
not two; the narrower first form is recorded here rather than left implied, because a later seat reading
only the surrounding entries would not otherwise know the scope had moved.

**Why both halves exist.** Naming the author of a document is citation, which is what a bibliography does
everywhere, and removing the name would make the site worse at crediting work. Describing by role the person
whose post is the evidence stops the site turning an individual into the subject of a claim about their
employer. Neither extreme was chosen because each half protects something the other does not.

**The rule ratifies the file rather than changing it.** Three seats wrote person-carrying references on
different days with no written rule, and all three landed inside it: `CH-1089` names the author of a
standards-discussion thread published under his own name, while `CH-1087` and `CH-1088` describe by role the
authors of personal posts used as evidence about Aptos and the Internet Computer. Nothing was edited to
comply.

**A handle is a locator, not a name.** `CH-1087` and `CH-1088` carry the account handle beside the role,
because the handle is in the URL and is what lets a reader find the post at all. That is not the same act as
naming the person, and the rule does not reach it.

**Checked across every reference file, not assumed.** Four further references name a person, and all four
are author citations: `CU-0107` and `HW-0066`/`HW-0067` are company blog posts bylined by their own chief
technology officer, and `AL-0053` is an academic paper carrying its three authors. No reference anywhere
names a person whose post is being used as evidence. The sweep was a check and produced no edits.

**The Bitcoin case is what widened the rule, and the nine names stay.** A detail line of the Bitcoin row
names nine Bitcoin Core developers in site prose as the signatories of a public statement of 3 December 2026
making post-quantum signatures their top priority. They signed under their own names for exactly that
purpose, so they are authors cited as authors — and here the signature list **is** the evidence: without it
the claim is weaker and a reader cannot check who made it. The row was not changed.

**It sits beside the standing rule that the site does not name private individuals, not against it. The
distinction is authorship, not prominence.** A well-known person whose private remark is quoted as evidence
is still described by role; an unknown person who put their name to a public document is still named. Fame
does not earn a name and obscurity does not forfeit one.

**What the published prose actually contains, counted rather than assumed.** On `main`'s built Blockchains
page the nine-name list appears **once**, not repeatedly, and two further people are named in prose: ten
developers are described as led by the author of "Design for a Bitcoin cryptography upgrade", and a line of
wallet guidance is attributed to the person who published it. Both are authors cited as authors. So the rule
reaches three distinct prose patterns on one page, which is a better reason to write it down than any repeat
count would have been.

**The edge a later seat will hit, named here because it is genuinely close.** That guidance line rests on a
personal X post, and `CH-1087` and `CH-1088` rest on personal X posts too, yet one is named and the others
are described by role. The difference is what the post is being used for: the guidance is its author's own
recommendation, attributed to him, while the other two are evidence of what Aptos and the Internet Computer
are doing — a claim about an employer. **Ask what the claim is about, not what platform it was published
on.**

**Alternatives considered:** naming in both cases, rejected because it makes a private person the subject of
a claim about a company; describing by role in both cases, rejected because it strips authors of credit and
breaks the one thing a citation is for; and keeping the rule to reference fields, rejected by the maintainer
because the same act of citation happens in prose and a rule that stopped at the field boundary would have
forced the nine signatories out of a line that needs them.

**Decided by:** the maintainer, in two steps the same day — the reference rule first, then the extension to
prose on the Bitcoin case, both settling a question an assistant raised and had declined to decide.

### D347 — A retired source says so in its own title, for these three references only (2026-12-23)

**Decision:** `CH-0606`, `CH-0640` and `CH-0641` each carry, after their existing description, that upstream
deleted the file with the WIP-1006 proof system in pull request 1283 on 14 December 2026 and that the
citation is pinned at commit `edd0e697`, where it remains. The descriptive text is kept: it accurately
describes what that commit contains, which is the point of a pin.

**Why:** the References page lists a reference out of its row's context. The cells carry the past tense, so
a reader who arrives through the row is told; a reader who arrives through the References page reads three
titles describing a live mechanism and has no way to know the code is gone.

**This refines [D341](#d341--a-source-retired-upstream-is-kept-and-the-cell-is-rewritten-in-the-past-tense-around-it-2026-12-23).**
That entry said "the cell carries the tense; the reference carries the record", on the view that annotating
one title meant annotating three and was churn. The maintainer went further: the record should say that it
is a record. All three are still kept, which D341's reason still governs.

**Three references, not a rule.** The maintainer chose these three specifically and declined to make it
site-wide, so no other reference's title was touched and no sweep was run. A general rule would mean
re-checking every pinned citation against its project's current head on a schedule nobody has agreed, which
is a larger commitment than this page needs.

**Alternatives considered:** deleting the three, rejected under D341 because a retired source a row once
rested on is evidence of what was true then; replacing the descriptive text with the retirement note,
rejected because the pin still resolves and the description is still accurate for what it points at; and a
site-wide annotation rule, declined by the maintainer.

**Decided by:** the maintainer.

### D348 — An AI-authored research note is cited only where it is the primary source for itself (2026-12-23)

**The source:** Anthropic, *crypto-notes*, 223 cryptography research notes, first published 22 December 2026,
https://github.com/anthropics/crypto-notes (accessed 2026-12-23).

**Decision:** A row may cite a note from a collection of AI-authored cryptography research notes only where
the note is the primary source for itself. A note that reviews somebody else's design is commentary, and the
row cites the design. A note that presents its own design may be cited for that design, as any project's own
publication would be.

**Why:** the site's source rule has always been the primary source over the aggregator, and its test is
whether a source speaks about its own system or about somebody else's. **That test does not change because
the author is an AI** — it is the same test applied to a new kind of author. One note in this collection
reviews a Bitcoin output-type proposal the Bitcoin row already cites from the proposal's own thread, so that
row keeps citing the thread. Another presents a threshold signature protocol of its own, and for that
protocol it is primary.

**What the collection says about itself**, which is why the question arose: the notes are published as rough,
unpolished working ideas, "as is" without warranty of any kind, with corrections not accepted. Almost every
note is bylined to an AI and names no human author. The collection claims no review, and it also claims no
absence of review — a different AI-authored source states that nothing in it has been checked by a human, and
importing that wording here would misrepresent this one.

**Two limits a citation must respect even where one is allowed.** The notes grade their own claims, and the
most relevant one states that no theorem in it concerns code: every proof is about a design, never about an
implementation, so a row citing a proved claim must not let it read as a claim about software. The same note
gives its own ceiling, that the step from an idealised function to a real hash or cipher is the main limit,
and says its own signing programs are not constant-time and do not clear secrets. **A citation that omits a
source's own stated limit overstates it.**

**The companion ruling, recorded here so the two sit together:** a topic skill may cite such a note while
naming which grade the note gives that claim, while the cryptography reviewer's standing list of sources
stays clear of it. A standing list lends authority before any claim is read; a graded citation does not.

**Nothing on the site cites such a note as of this entry.** All of the collection's notes were checked
against the tracker and none moves a level, a row or a figure. The rule is written before it is needed.

**Alternatives considered:** never citing one, which is the existing treatment of another AI-authored
research source and was the assistant's recommendation, rejected by the maintainer as too broad for a source
that grades its own claims; citing one wherever nothing else states a fact, rejected because that is the
aggregator case the source rule already excludes; and leaving the rule unwritten until a note first matters.

**Decided by:** the maintainer, who asked what such a note actually is before ruling, and ruled on the
distinction rather than on the author.

### D359 — When a project's documentation and its own contract disagree, the row says both (2026-12-23)

**Decision:** Stork's row records that Stork's documentation names EIP-712 for its signatures while its EVM verifier applies the Ethereum signed-message prefix instead, with no domain separator in the file. Both are cited, and the row says which is which.

**Why:** the rule that a row is built from the project's own material does not say which of two of its own statements wins when they disagree. Writing only the documentation would misdescribe the deployed contract; writing only the code would hide that the project describes its own system differently, which is a thing a reader integrating against it should know.

**It changes nothing about the level.** Either way the scheme is ECDSA over secp256k1, so the post-quantum exposure is identical, and the row says that too, so the disagreement is not read as a security finding.

**Alternatives considered:** citing the code alone as the stronger source, rejected because the documentation is the statement most readers will meet first; citing the documentation alone, rejected because the site's own convention is to report what the verifier does; and leaving the conflict out, rejected because the row would then be unverifiable against whichever source a reader opened.

**Decided by:** a seat applying the oracles post-quantum review, as an assistant default. The draft claimed EIP-712 from the documentation and had not read the verifier.

### D360 — The oracle draft's claims that did not reach the data, and why (2026-12-23)

**Decision:** six claims in the draft behind the new oracle rows were not written to the data, each for a stated reason.

- **A real name for the author of the UMA forum post.** The draft named a person; the post carries a forum handle only, and the draft itself said the author's current role could not be confirmed. The row and the reference name the handle.
- **"A bond of 5 million UMA, a 10-day wait, and a 2-of-4 multisig" on UMA's emergency path.** These are contract settings the draft read on-chain and the review did not re-read. The row states the shape — a bonded proposal, a waiting time, one named executor — which the contract source supports on its own.
- **"21 days" for Tellor's stale validator set.** The unbonding period is a constructor argument, not a constant in the source. The row says the set must have gone stale, without a number.
- **"97 registered providers; the top 25 exceed half the weight" for Flare.** A live figure that changes, read from the chain and not reproduced. The row gives Flare's own "about 100 data providers" instead.
- **"The repository DIA's documentation links for that code is not public."** The repository is indeed not public, but none of the DIA pages read carries a link to it, so the sentence attributes something to the documentation that was not found there. The row says only that the Cardano contract is the signer check available in public source.
- **The draft's comparison with another readiness tracker.** Another tracker is never a source here, so its agreement is not evidence and its disagreement is not a finding.

**Why:** each of these would have put a figure on the page that the cited source does not carry. A level and a row are read as checked claims, so a number read once and not reproducible is worse than no number.

**Alternatives considered:** carrying each claim with a hedge such as "reportedly", rejected because the site has no such register and a hedge on a figure still publishes the figure.

**Decided by:** a seat applying the oracles post-quantum review, as an assistant default.

### D364 — Three scheme claims resting on a competing tracker alone are not written (2026-12-23)

**Decision:** three claims proposed for the new chain rows are left out entirely, because the only source offered for each was a competing tracker's page: Kite's signature schemes, MegaETH's use of BN254, and Katana's use of PLONK over BN254.

**Why:** D63 says a row's level, scheme or parameter is never built on an aggregator, and D317 says a competing tracker may be cited for its own author's plans and never for its assessments. A scheme is a parameter, so all three fall squarely inside the rule.

**The rule has no test to catch this one.** The tracker-host tests work from the list of trackers on the About page, and that page does not name this one, so a citation to it would have landed without a single check complaining. The data is only as good as the rule was applied by hand.

**One of the three was also unnecessary.** Katana's prover is SP1, which the Rollup proof systems page already grades, and the `sp1` row already carries the BN254 fact from Succinct's own post. Restating it on the chain row would have put the same claim in two places, to be corrected twice.

**What replaced the third:** Katana's own security overview states that it runs "a minimally customized version of the OP Stack, augmented with Succinct's SP1 prover", so the link to SP1 comes from Katana and needs neither that tracker nor L2BEAT.

**The tracker was read and is not cited.** It was useful for deciding where to look, which is reading rather than citing, and the absence checks it would have corroborated were redone from the projects' own channels instead.

**Alternatives considered:** citing it as one attributed detail, which D63 permits; rejected because what it was offered for was the scheme itself, which is the one thing the exception does not cover.

**Decided by:** a seat reviewing the research, as an assistant default, accepted by the maintainer with the go for the rows.

### D374 — A project's own benchmark figures are published, with the cluster and the missing report named (2026-12-24)

**Decision:** the throughput figures Sei Labs published on 23 December 2026 go into the Sei row's details, as the thread gives them, with three things in the same sentence that carries them: who measured them, the date, and that the cluster was private and no report documents it.

**Why publish them:** the row already carried the cost side of Sei's own arithmetic — 2,420 signature bytes, about 484 MB per second at 200,000 transactions per second — so leaving the throughput out would have presented half of one project's figures as the whole of them.

**Why the conditions are not a trailing clause:** "265k TPS post-quantum" is the kind of figure a reader quotes without its sentence. Putting the attribution, the date and the private cluster at the front means a reader has to ignore the sentence to misuse the number, rather than merely stop reading it early.

**What the row does not do:** it does not round the figures into tidier ones, and it does not let them move a level. Accounts and consensus stay `planned`, because a benchmark cluster sits below `planned` on this site's scale and nothing ran on a public network.

**Alternatives considered:** one sentence with no numbers, rejected because the figures are the announcement and a reader looking for them would go to the thread unguided; and waiting for the benchmark report, rejected because the row can say the report is missing, which is itself worth publishing.

**Decided by:** the maintainer, on 2026-12-24, on a seat's recommendation.

### D375 — Two published Solana facts corrected, and the row now says that a merge is not an acceptance (2026-12-24)

**Decision:** the Solana row's SIMD-0772 detail no longer describes an open pull request. The proposal was merged at 16:07 UTC on 23 December 2026 as commit `22a89cb`, the file sits on `main` with status Draft and three feature entries each the literal `<feature-key>`, and the row says so. A new detail states that none of the three proposals behind Solana's dates is accepted, because a feature key is what acceptance assigns.

**Decision:** the edgenet detail no longer gives a seven-day time to live from 17 December. The cluster was recreated on 23 December 2026 with a new genesis hash, and its machine-readable status gives `ttl` 14d, so it runs to about 6 January 2027.

**Why:** both facts were live on the site, and both were wrong in the direction that flatters the project — an open proposal reads as less settled than a merged one, but a merged proposal reads as accepted, and a cluster whose lifetime has quietly been extended reads as more permanent than a test cluster is. The row has to carry the merge and the Draft status in the same breath, or the correction creates a worse misreading than the error it fixes.

**Why the fee-payer claim is now stated, not attributed:** the row hedged "Anza says" where the evidence is the cluster's own configuration. Its status file activates `TxV2Dev111...`, "Enable V2 transactions with typed signatures", at genesis, and SIMD-0759 specifies that a typed signer can be the fee payer. Two independent sources beyond the announcement is enough to state it.

**Why the two eights are separated:** Anza's private prototype ran 8 validators and the public edgenet cluster runs eight nodes. They are different clusters of the same size, and the prototype detail now says so, because a reader who met both numbers in one row would reasonably read the public cluster as the benchmarked one.

**What did not change:** the Accounts and Consensus levels stay `planned`. A proposal merged as a Draft with no feature key changes nothing about what runs, so the merge is not a level event.

**Alternatives considered:** dropping "pull request" and leaving the rest, rejected because "merged" without "Draft, no feature key" is the misreading the brief warned about; and pinning the SIMD citation to the merge commit alone, rejected because the merge date itself needs the pull request page to show it, so the row cites both — the pull request for the merge, the pinned file for the status.

**Decided by:** a seat, on 2026-12-24, on the team lead's brief; the brief's own statement that all three proposals carry the literal `<feature-key>` was corrected at source — only SIMD-0772 does, while SIMD-0742 and SIMD-0759 carry the template sentence "(fill in with feature key and github tracking issues once accepted)".

### D377 — NIST's 2030 and 2035 dates say whom they bind, on the five pages where a reader could read them onto a chain (2026-12-24)

**Decision:** where the site repeats NIST IR 8547's deprecation and disallowance dates, the sentence names what the status governs: NIST's own standards and guidelines, which bind US federal systems and the products validated against them. Five places were changed, all wording, no figure and no level.

- `data/assumptions.json`, the note under the assumptions table — the sentence that had no authority framing at all.
- `data/guidance.json`, the NIST row's `deadlines` — it gave bare dates in a column where every other authority's row says whether it binds and whom.
- `data/terms.json`, the CRQC entry — a deadline appended to the definition of a quantum computer.
- `data/quantum.json`, the "What the deadlines say" note — the sentence had no subject ("are deprecated after 2030").
- `content/learn/01-the-threat.html` — a scope clause in the NIST bullet, and one short paragraph after the three agency bullets saying that none of these dates binds a blockchain.

**Why:** the dates were accurate everywhere and scope-free in these five places, and a reader without the federal context carries them onto Bitcoin and Ethereum — then meets the same site saying those migrations have no dates at all, with nothing in between to retract the first reading. A deadline a reader could quote is a published figure, and whom it binds is part of the figure.

**What IR 8547 actually claims:** section 4.1.1 says NIST will "deprecate all quantum-vulnerable digital signature algorithms after 2030 and disallow their use **under NIST standards and guidelines** after 2035", and adds that "organizations may continue using these algorithms and parameter sets as they migrate"; section 4.1.2 says the same for key establishment. Section 4.1 defers the status terms to SP 800-131A, which covers "the use of cryptography by Federal Government agencies to protect controlled unclassified information". Section 1.2 names a broad audience — federal agencies, technology providers, standards organizations and CMVP laboratories — and section 1.1 calls the report "a blueprint for critical infrastructure owners and operators and other organizations", so the limit is on what the status governs, not on who may read it.

**What was left alone, and why each carries its own scope:** `data/standards-timeline.json` already said "disallowed under NIST standards and guidelines after 2035" and already explained what deprecated means — it is the wording the other five were brought to. The NIST glossary entry's subject is NIST itself. The three timeline entries each sit on a dated NIST or White House event. The `data/gaps.json` entry is about a FIPS 140-3 approved mode, which is the scope. The three algorithm pages that carry the dates — ECDSA (P-256), ECDSA (P-384) and RSA — are NIST's own algorithms and say "NIST plans to", while the two curves blockchains actually sign with, secp256k1 and Ed25519, carry no NIST date at all.

**Alternatives considered:** saying the guideline binds US federal agencies and stopping there, rejected because IR 8547 invites adoption well beyond them and the sentence would have been a second inaccuracy; adding a dedicated page or an About-page rule about standards scope, rejected as heavier than the problem, which is five sentences; and changing nothing on the ground that every sentence is true, rejected because a reader finishing the page with a false belief is the test that found this, and truth of each sentence is not that test.

**Not changed, and reported instead:** the algorithm pages attach the deprecation only to NIST's named curves, while IR 8547 Table 2 lists ECDSA and EdDSA as families without restricting the curve, and SP 800-186 appendix H.2 allows secp256k1 "to be used for blockchain-related applications". That makes the site's reach over secp256k1 and Ed25519 narrower than NIST's own, in the direction that cannot mislead a reader toward a deadline, and widening it would be a scope change nobody asked for.

**Decided by:** a seat, on 2026-12-24, on the maintainer's request for a check of whether the published site leaves the impression that Bitcoin must stop using ECDSA in 2030; the brief's own framing that secp256k1 sits outside NIST's approved curves was checked at source and is wrong, which is why no page now says it.

### D382 — A dedicated chain page derives every figure and may state none (2026-12-24)

**Decision:** a dedicated chain page ([D381](#d381--a-chain-with-more-material-than-a-row-can-hold-gets-a-page-of-its-own-and-one-page-shape-serves-every-such-chain-2026-12-24)) states no fact of its own. Every level, date, byte size, count, proposal statement and source on it is rendered from the data the rest of the site is built from: the chain's row of `data/categories/chains.json`, `data/algorithms.json`, `data/bitcoin-exposure.json`, `data/standards.json` and `data/diagrams.json`, through the helpers the category and algorithm pages already use.

The page's own prose lives in `data/chain-pages/<id>.json`: one lead per section, and nothing else.

**Why.** When the same fact lives in a row and again on a deep page, the two drift, and the deep page is the one nobody re-checks. This repository has paid for that twice: a reference pinned to a commit hid a retirement, and the published site named a deleted proof system for nine days. A second copy of a figure is the failure, so the design is that there is no second copy.

**The guard is that a lead cannot cite.** On this site every factual claim cites its source, so a block that may hold no reference cannot carry a claim. The loader therefore refuses a `[[REF]]` marker and a `refs` key anywhere in a chain page's prose file.

**It also refuses a digit outside a `[[std:…]]` marker.** A figure, a date, a version, a byte size or a parameter set typed into a lead is a copy of something the row already states, and a digit is a cheap and exact proxy for all five. A standard marker is exempt because the number a reader sees in it comes from `standards.json` and not from the author's keyboard.

**What to do when a lead needs a claim.** Put it in the row, which cites. A claim the page genuinely needs and no row carries is a data gap, to be raised rather than written into prose; a claim in a block that cannot cite is precisely the drift this rule exists to prevent.

**One function decides the sections for the renderer and the validator alike**, `sitedata.chain_page_sections`, so a lead is required for exactly the sections a chain's page draws. A lead for a section the chain's data cannot fill is an error, not prose nobody reads.

**What this does not promise.** The rule stops a figure being restated; it does not stop a lead framing something badly, and general background in the site's own expository voice — the kind the lessons carry — is still allowed. What it does guarantee is that no number, date or level on a dedicated chain page can be wrong while the row is right.

**Alternatives considered:**

- prose in the renderer, as `render/bitcoin_exposure.py` holds its page's prose, rejected because ten chains would put a data file inside a Python module, and because prose reviewed as code is prose nobody reviews;
- prose as an HTML fragment under `content/`, as the lessons are, rejected because a free-form fragment cannot interleave the derived blocks without a new marker form, and a new marker form would touch every page's validation;
- a structured `proposals` list on the row for the page to tabulate, rejected outright: it would hold the same statements as the row's `details` in a second place, which is the drift this entry exists to prevent;
- banning digits in the prose by convention rather than in the loader, rejected because the convention would hold exactly as long as the person writing the tenth page remembered it.

**Decided by:** a seat, as the answer to the question its brief put as the one that decides whether these pages work. The maintainer asked for the pages; the citation rule and the digit rule are the seat's, and the run orchestrator accepted them as stronger than what was asked for.

### D384 — The Bitcoin row states the two designs' BIP and implementation status symmetrically (2026-12-24)

**Decision:** the Bitcoin `accounts` cell no longer says that Waystone "has no BIP of its own, no code and no activation date published" while naming only Hashstone's repository. It now says that **neither** design has a BIP in the BIPs repository and **neither** has published an activation date, names where each one's draft lives, and says which of the two carries reference code. A dated `details` bullet carries the implementation status for 22 December.

**Why the old sentence had to go:** it was true and asymmetric. A reader could infer that Hashstone was ahead on BIPs because only its drafts were placed, when in fact Waystone has no BIP either and depends on an unsubmitted draft of its own kind.

**What the symmetry turned out to be**, after the sources were read rather than assumed:

- The flag-byte **mechanism** Waystone uses is specified in the **CHECKSIGMUX** draft, whose author line names `conduition`, Ethan Heilman, Mikhail Kudinov and `notmike` — **none of the ten Waystone authors**, who are named in the 7 December post as "Andrew, Cory, Greg, Jonas, Matt, Michael, Murch, Pieter, Tim and I [AntoineP]". So it is a third group's draft that the 17 December Waystone post links, not Waystone's own repository. The row says dependency and nothing about the relationship between the two groups. **It says "mechanism" on purpose:** a cryptographic review of the draft established that it defines no flag value for any post-quantum scheme — "No signature scheme flags are defined in this BIP", every one of the 256 values reserved at the cited commit, and the repository's only assignment is flag byte `0x02` for BIP-340 Schnorr, a classical scheme. A reader sent to look for "the flag byte Waystone uses" would have found an empty table.
- Hashstone's drafts sit in a fork of the BIPs repository and **do** carry reference code and test vectors.
- On implementation the asymmetry therefore runs **toward Hashstone**, the reverse of what the old sentence risked implying. A sentence that evened out the BIP status while hiding that would have replaced one misleading impression with another, so the row names both.

**The `details` bullet for 22 December** records that the Hashstone authors opened a Bitcoin Core implementation on their own fork of Core — two open pull requests, SHRINCS and P-521 verification (347 files, **most of them a vendored secp521r1 subtree**, named so that a reader who clicks does not read 347 as enormous) and the P2MR and leaf-version-`0xc2` consensus rules (50 files, about 3,250 lines) — and that neither is in Bitcoin Core itself.

**The absence half was checked by reading, not only by searching.** The claim is that **the Waystone authors** had published no implementation of their own as of 24 December 2026, with the date inside the sentence so it cannot be read as timeless. What was read, all on 24 December: the Waystone thread end to end (9 pages, 175 posts, 17–24 December, its last post the same day), in which the authors mention no branch, patch, pull request, signet or timeline; the 7 December design thread, whose only statement about code remains an intention to produce "BIP drafts (with code)". What was searched: GitHub for a `waystone` repository (none), `bitcoin/bips` for a Waystone, CHECKSIGMUX or `0xc2` pull request (none; only SHRINCS #2407), 100 branches each of the two authors' own forks of Bitcoin Core (no matching branch), and the CHECKSIGMUX repository itself (three documents, no code, test vectors "[TBD] pending parent BIP finalization").

**The absence is scoped to the authors because a reader's code exists.** A repository posted to the thread on 18 December holds a synthetic Waystone regtest replay, which its own description calls "not a wallet release" and which signs nothing. A flat "Waystone has no implementation published" would have been false to anyone who read the thread, so the bullet names that fixture without inflating it, and without naming the pseudonymous individual behind it — the reference carries the URL.

**The Accounts level does not move.** It stays `planned`, for the reason [D380](#d380--the-bitcoin-row-follows-hashcover-to-hashstone-and-the-accounts-level-does-not-move-2026-12-24) gave for the proponents' signet: an unmerged pull request on a third party's fork of Bitcoin Core is not Bitcoin Core, and a reader's regtest fixture is further from it still.

**Not claimed here, and why:** the Waystone thread links a third proposal, Stonehedge, and posts on page 8 assert unattributed prototypes, a pull request number and a review site. None of it went into the row on this pass, because a proposal linked in passing is not established by that link, and a poster who names no author for a prototype has given nothing to check. Stonehedge was looked up at source later the same day and does have a published draft of its own, which [D386](#d386--stonehedge-and-freestone-are-real-published-and-smaller-than-the-two-designs-2026-12-24) adds to the row.

**Decided by:** the maintainer asked for the symmetric restatement; the wording, the reference-code clause and the implementation bullet are a seat's, and the run orchestrator accepted them after verifying the authorship finding independently.

*Correction, 2026-12-24:* this entry first said that Stonehedge "and something called Freestone are discussed in the thread by two posters". Freestone is named nowhere in the Waystone thread's 180 posts, and it builds on Hashstone, not Waystone; both Stonehedge links in that thread are its own author's, not two posters'. The paragraph above is rewritten to what the sources say.

### D385 — Both proposals' draft specifications are stored, and one of them cannot be a submodule (2026-12-24)

**Decision:** the two draft repositories the Bitcoin row now cites are stored locally, through the `add-resources` workflow, so a later re-search reads the drafts rather than only the forum posts about them.

**Where they went and in what form:**

- The CHECKSIGMUX draft is stored as **a tracked file copy, not a submodule**. Upstream is a **SHA-256 git repository**, and git refuses it: "cannot add a submodule of a different hash algorithm". There is no gitlink that can hold a 32-byte commit id in a SHA-1 tree, so the three documents are tracked directly, pinned to the reviewed commit, with the update path written down (clone to a scratch folder, review, copy over) because there is no `.git` to pull.
- The Hashstone drafts are stored as a **partial, sparse** submodule holding only the two draft files, their test vectors and reference code. Upstream is a fork of the BIPs repository, so everything else would duplicate the canonical copy already stored — and a second copy of every BIP invites a later reader to cite a fork's drifting copy as the BIP. The pin is the commit, not the branch, because a pull-request head can be force-pushed.

**Safety review, which the maintainer's request did not waive:** both passed with 0 FAIL. The two warnings on the Hashstone drafts are the transaction hex in a BIP test-vector file and a differential test harness that runs a verifier the reader builds themselves, whose path is an argument; it downloads nothing. Neither repository ships any agent or MCP configuration, and neither contains text addressed to an AI.

**Why it is worth the storage at all:** the site's own rule is that a re-search reads the project's current tree, and both designs' specifications live outside the BIPs repository where nobody would think to look. The resources' README states, in its first screen, that every document in them is an unsubmitted draft with `BIP: ?`, so that a later reader cites them as drafts and reads numbered BIPs from the canonical copy.

**Decided by:** the maintainer asked for both repositories to be stored; the forms, the sparse patterns and the file-copy fallback are a seat's.

### D386 — Stonehedge and Freestone are real, published, and smaller than the two designs (2026-12-24)

**Decision:** the Bitcoin row gains one dated `details` bullet for **Stonehedge** and **Freestone**, each with its own reference. The accounts cell is not touched and the Accounts level does not move.

**Why they earn a bullet and not a clause in the cell.** Both turned out to be published rather than conversational, which is what [D384](#d384--the-bitcoin-row-states-the-two-designs-bip-and-implementation-status-symmetrically-2026-12-24) could not establish from a link in a thread. Neither is a camp: one author each, no BIP, no repository and no reference code, so putting them in the cell beside the two designs' BIP and implementation status would manufacture a third and fourth camp out of two forum posts.

**What each one is, read at source on 24 December 2026:**

- **Stonehedge** has its own thread, opened 20 December, with a Specification section. It adds a standalone secp256k1 key type to Waystone whose spend is either an ordinary secp256k1 signature by the outer key, or an inner override key proving a stated relation to the outer key, followed by a signature by that inner key. The first variant is valid only before the tripwire triggers; the second is always valid by the consensus rules but nonstandard until it does, so a trigger need not freeze the coins.
- **Freestone** has its own thread, opened 22 December. It is Hashstone with an opt-in tripwire on each leaf, so that a trigger for a curve disables only the leaves that opted in.

**Each author's own statement of status is what the row quotes**, because it is both the most accurate and the most conservative wording available: "a quick draft of a proposal" for Stonehedge, "a rough sketch, not a spec" for Freestone. Neither needs a hedge written by this site on top of its author's own.

**"Extension" is Stonehedge's own framing, not a reader's gloss:** its post says "This proposal adds standalone secp256k1 as a key type to Waystone". Freestone, by contrast, builds on **Hashstone**, so the two are not variations on one theme.

**Authorship was checked, not inferred from who linked them.** Stonehedge's author is none of the ten Waystone authors and writes of "the Hashstone and Waystone camps" from outside both. Freestone's author asks the Hashstone authors whether his idea belongs on their proposal, and tested it on their signet as a user of it. So the row says that each came from one person outside both groups of authors, which is the load-bearing fact.

**The Accounts level does not move**, for [D380](#d380--the-bitcoin-row-follows-hashcover-to-hashstone-and-the-accounts-level-does-not-move-2026-12-24)'s reason a fortiori. If an unmerged pull request on a third party's fork of Bitcoin Core does not move it, a forum draft with no code cannot.

**Absence checks that came back empty**, all on 24 December: `bitcoin/bips` at its current head carries no Stonehedge or Freestone BIP and no pull request for either; GitHub has no repository under either name; and no publication outside the forum covers them. Freestone's author did spend 80 transactions through every combination of five leaf kinds on the Hashstone signet, and says himself that the signet has no tripwire rule, so "nothing here shows a leaf being closed" — the row therefore claims no implementation for either.

**Naming:** the row names neither author. Freestone's author posts under his own name and could be named; Stonehedge's is a pseudonymous handle and may not be. Naming one and not the other would make a rule about pseudonymity look like a judgement about the proposals, so both references carry the author as a citation identifier and the row's prose carries neither.

**Alternatives considered:**

- a clause in the accounts cell, rejected as above;
- two bullets, one each, rejected because the bullet's first sentence is what both have in common and splitting it would state it twice;
- nothing at all, which is what D384 chose on the evidence it had, rejected because the evidence is now a published draft with a specification rather than a mention in passing.

**Decided by:** the maintainer asked for Stonehedge to be presented on the site; the weight, the wording and the naming are a seat's, and the run orchestrator accepted them.

### D387 — The leaf-version 0xc2 collision: two encodings, and a numbered BIP that already holds it (2026-12-25)

**Decision:** a dated `details` bullet in the Bitcoin row records that two drafts specify tapscript leaf version `0xc2` with different public-key encodings, and that BIP 441, a numbered BIP assigned on 25 March 2026, already uses that tapleaf version for an unrelated proposal. `data/standards.json` gains a `bip-441` entry so the row's marker resolves.

**The bullet states the collision and not its consequence.** A cryptographic review inferred that a node following one design could read another design's well-formed outputs as anyone-can-spend. That inference may well be right, but **no source states it**, and the maintainer declined twice to publish reasoning the site would be asserting on its own authority. A later seat must not add it as an improvement: the bar is a source, not plausibility.

**What the check overturned, and this is the point of the entry.** The work was commissioned as "three designs claim the same leaf version with incompatible key-encoding rules", on the strength of the Hashstone draft's own sentence that "libbitcoin's PANIC and CHECKSIGMUX, which also define leaf version 0xc2, put a flag byte before every key instead". Reading the three documents at source found two encodings, not three:

- **PANIC never held a third encoding.** Its version 0.4.0 of 20 December 2026 adopted CHECKSIGMUX's flag byte and named CHECKSIGMUX as the assigner of the leaf version, adding only the two flag values CHECKSIGMUX leaves undefined. So on 22 December there were two mechanisms across three documents, with PANIC on CHECKSIGMUX's side.
- **And by 23 December PANIC was not a claimant at all.** The commit "Unify the PANIC proposal with Hashstone" replaced the flag byte with selection by public key size. Version 0.5.0 does not define `0xc2`: it points at the Hashstone draft as the assigner and says "This document adds nothing to either and changes nothing in either". Its rationale now gives the flag byte as a cost.
- **So the Hashstone draft's sentence was true when written and stale a day later.** It is still the text at that draft's head of 22 December. The bullet therefore brackets the quotation so it applies to CHECKSIGMUX, then says separately that the same sentence names PANIC and what PANIC did on the 23rd — a reader must not conclude that PANIC uses a flag byte, nor that the Hashstone authors wrote something false.

**The durable fact came from the formality.** The brief asked, as a box to tick, whether any numbered BIP assigns leaf version `0xc2`. One does: BIP 441, "Restoration of disabled script (Tapleaf 0xC2)", status Draft, `Assigned: 2026-03-25`, which re-enables fifteen opcodes removed in v0.3.1 and has nothing to do with post-quantum signatures. It outranks every document above — numbered, in the BIPs repository, and nine months older.

**The absence claim was established by reading, not by grepping.** "Neither 0xc2 draft mentions it, nor does PANIC" rests on the five draft documents proper: the Hashstone `bip-tapscript-c2` and `bip-p521-schnorr` drafts, CHECKSIGMUX's two, and PANIC. Two hits for "441" in the stored trees are **not** counter-examples and were checked individually: one is the `bitcoin/bips` index the Hashstone fork inherits, which lists every BIP including 440 and 441, and the other is the digits appearing inside hex transaction blobs in a test-vectors file.

**Every clause carries its own date**, because two of the four documents moved within three days of each other and a timeless sentence here would have been wrong within a day.

**A standing lesson for rows built on a rival's description.** This row has now been wrong once in exactly that way: a proposal's characterisation of a competitor is a claim by an interested party and is dated by the day it was written, not by the day it is read. Check the competitor at its own head before repeating it.

**Alternatives considered:**

- the two encodings alone, without BIP 441, rejected by the maintainer because the site would then say two unsubmitted drafts clash over a leaf version while the repository that assigns leaf versions has already given it away;
- the bullet as briefed, rejected because it would have published a characterisation of PANIC that PANIC contradicted the day before;
- the spendability consequence, declined twice, as above.

**Decided by:** the maintainer, who approved both halves and the `bip-441` standards entry after the check came back; the seat stopped before writing rather than build on the brief, and the run orchestrator confirmed BIP 441 independently.

### D389 — A chain page's prose frames the question its section asks, and never says where the chain stands (2026-12-25)

**Decision:** a lead in `data/chain-pages/<id>.json` says what the section below it answers and how to read it. It does not say where the chain stands. "Accounts are live while consensus is still classical" is forbidden on a chain page even though it carries no digit and no reference, and so is any other sentence that would have to be rewritten when the row's level, date or scheme changes.

**Why.** [D382](#d382--a-dedicated-chain-page-derives-every-figure-and-may-state-none-2026-12-24) refuses a reference and a digit, which stops a figure being copied into a lead; it does not stop a state being copied in words. A sentence describing where the chain stands is the same failure in prose: a claim in a block that cannot cite, on the page nobody re-reads when the row moves on.

**The loader cannot catch it,** because no pattern separates "accounts are live" from a legitimate frame. So the rule is written here and applied when the prose is written and reviewed, rather than left to a check that cannot exist.

**How it reads in practice.** The four migrating chains' pages frame conditionally rather than factually. "Where a scheme is one an account chooses, the cell grades what the network supports, not how many accounts have taken it up" stays true at every level the Aptos row could hold, and it still tells a reader something about Aptos. Where a chain's situation is worth naming, the page names the kind of situation and lets the rendered blocks say its current value.

**A lead also survives a list that is nearly empty.** The Ethereum page's "this chain elsewhere" section renders one link today and more when the data grows, so its lead promises neither a plural nor a count that may not be there.

**Alternatives considered:**

- leads that describe the chain as it is, rejected: they read better on the day they are written and are wrong on the day the row changes, which is the drift D382 exists to prevent;
- one shared lead text for every chain, rejected because a page that frames nothing specific to its chain adds no order, and order is the only thing these pages add;
- a loader check, not attempted, for the reason above.

**Decided by:** the seat that wrote the Ethereum, Algorand, Aptos and Canton pages, as a default for the maintainer to accept or refuse.

### D393 — A repository path that cites code is not the naming of a private individual (2026-12-25)

**Decision:** a published surface may carry a code repository's real path, `<owner>/<repo>`, even where the owner element is an individual's account rather than an organisation's. The Solana carousel keeps `apfitzge/agave at 4a6dd2f` on a card face. The rule against naming a private individual is unchanged everywhere else, and a pseudonymous forum handle remains a private individual.

**Why.** A repository path is the identifier of the code, not a description of a person. A reader who wants to check which software eight nodes were running can only find that fork by its real path, and a pinned commit beside a renamed owner is a citation that no longer resolves. Removing the owner would keep the claim and discard the means of checking it, which inverts what the citation is for.

**What was established first.** Every one of the 198 repository owners the site cites across `data/references/` is an organisation or a project, so this is the first individual account to appear on a published surface. It was ruled rather than assumed for that reason.

**The boundary.** This covers a path that cites code. It does not license naming an individual in a row, a decision entry or a card face as a person, and it does not reach a handle that appears as an author, a commenter or a forum participant. The test is whether the string identifies a repository or identifies a person.

**Alternatives considered:** reducing the card to "one engineer's fork of Agave at 4a6dd2f", which the surrounding text already says in words. Refused by the maintainer: it keeps the commit pin but leaves the fork unfindable. Dropping the citation entirely was refused for the same reason and more strongly, since it removes the pin as well.

**Decided by:** the maintainer, overruling an assistant recommendation to reduce the path.

### D418 — A figure of a design that was passed over says so in its own caption (2026-12-25)

**Decision:** `ethereum-xmss-stark-aggregation` keeps its drawing and gains its standing. Its caption now says that this is the design PQ Orbit was chosen over on 22 December 2026, and two paragraphs at the foot of its text description give what EIP-8558 does and what All Core Devs Consensus #194 decided. The figure itself is unchanged, because it is accurate about EIP-8530.

**Why: a caption that leans on the text beside it travels without it.** On the Blockchains page the figure sits next to a row whose consensus cell says PQ Orbit is Izar's lead change, so a reader of that page had the context. A caption is quoted, linked and read on its own, and this one named STARK aggregation as what replaces BLS without a word about the proposal that removes the dependency on it. A reader could take aggregation for the plan.

**This is the failure the repository already recorded once**, where a row restated as current a proof system its project had deleted, and the citation resolved cleanly for nine days because it was pinned. A pin, or an accurate drawing, is not a statement of standing.

**Why the figure stays at all.** Both designs are drafts, and the aggregated one is what the December choice was made against, so a reader of the consensus row meets it either way. Deleting it would lose the alternative that the decision turned on.

**Alternatives considered:**

- redrawing the figure to show PQ Orbit instead, rejected because PQ Orbit's own parameters and the Izar activation date are open, and a figure of an undecided design is the mistake this entry is about;
- deleting the figure, rejected above;
- leaving the caption and relying on the row beside it, rejected above.

**Decided by:** the team lead, ruling on a finding a seat raised and recorded rather than acted on.

### D417 — The registration figure said 72 bytes where EIP-8483 says 80, and one claim in it is older still (2026-12-25)

**Decision:** `ethereum-validator-key-registration` is corrected from "72 bytes of PQ material (a leanXMSS public key, 36 B, and 36 B intended for VRF data)" to 80 bytes, 40 B and 40 B. EIP-8483 says "80 bytes of post-quantum material, starting with the 40-byte leanXMSS public key" (Draft, created 2 November 2026, read 25 December 2026, https://eips.ethereum.org/EIPS/eip-8483).

**How it was found.** The figure's own text description, directly beneath it on the page, already said 80 bytes and a 40-byte key. Picture and description contradicted each other wherever the figure is drawn, and the description was the one that matched the source. It was found by redrawing the figure for [D416](#d416--the-last-two-figures-that-carried-their-role-in-the-fill-are-redrawn-and-one-named-figure-never-had-the-defect-2026-12-25), not by any check.

**The gap this exposes is structural, and it is still open.** A figure is two statements of the same fact — the drawing and the text description beside it — and **nothing in this repository compares them**, because the drawing is an image. `build.py --check` validates the data and cannot read an SVG's text; the tests check an SVG for scripts, external references and its size, never for what it says; and a search of `data/` for a wrong figure finds nothing, because the number is rendered into the picture. The wrong byte count entered on 12 December 2026 and was served from `docs/` for thirteen days under a description that gave the right one.

**What would close it** is a check that reads the text nodes of each SVG and fails when a number in the drawing appears nowhere in that diagram's caption or description. It is not written here: it needs a rule for which numbers must match, and the figures use shorthands the prose spells out, such as "40 B" for "40 bytes". Recorded so the next person meets the question rather than the defect.

**A second claim in the same figure is stale, and is not corrected here.** The figure says only 0x02 credentials can register and that 0x00 and 0x01 requests are ignored. EIP-8483 now reads "Validators with 0x01 or 0x02 (compounding) withdrawal credentials can register. The consensus layer ignores requests for validators with 0x00 (BLS) credentials", so a 0x01 validator can register today.

**Why that one was left.** The same claim is in the figure's description and in the Ethereum row's own upgrade path, which cites CH-0142 for it. Correcting it changes what the Blockchains page claims, which belongs to whoever re-searches that row, and a figure may not contradict the row it restates. It is raised with the team lead rather than applied.

**Decided by:** a seat, for the byte count, as a correction forced by the source. The credentials claim is referred and not decided.

### D419 — The 0x02-only rule is corrected in all three places, and the consequence it carried survives it (2026-12-25)

**Decision:** the Ethereum row's `path` step 2, the `ethereum-validator-key-registration` description and the drawing all drop the claim that only compounding (0x02) credentials can register. They now say that 0x01 or 0x02 credentials can register and that the consensus layer ignores requests for 0x00 (BLS) validators. This settles the claim [D417](#d417--the-registration-figure-said-72-bytes-where-eip-8483-says-80-and-one-claim-in-it-is-older-still-2026-12-25) referred rather than decided.

**Why:** EIP-8483 reads "Validators with `0x01` or `0x02` (compounding) withdrawal credentials can register. The consensus layer ignores requests for validators with `0x00` (BLS) credentials" (Draft, created 2 November 2026, read 25 December 2026, https://eips.ethereum.org/EIPS/eip-8483).

**When it changed, and it changed twice.** The restriction entered on 7 December 2026 and was lifted on 14 December 2026, by successive revisions of the same draft. The row was written on 11 December, inside that one-week window, so it was right when published and wrong eleven days later.

**The consequence clause survives the correction and widens.** The row said that a stake whose withdrawal address is an ECDSA account still depends on that key. Both 0x01 and 0x02 credentials carry a 20-byte execution address, and the consensus layer checks the request comes from it, so the dependency holds for 0x01 validators too — which is where most staked ETH sits.

**The consensus layer, not the EIP, is what applies the rule.** EIP-8483 defers the credential check to consensus-specs, whose Heze specification gates registration on `has_execution_withdrawal_credential`, defined in Electra as 0x01 or 0x02 (ethereum/consensus-specs, `specs/heze/beacon-chain.md` at commit 3a25c7c, read 25 December 2026, https://github.com/ethereum/consensus-specs). A re-search of this claim that reads only the EIP is reading the weaker of the two sources.

**So the error was not only staleness, and this is the part worth keeping.** The consensus layer accepted 0x01 while the draft was still 0x02-only: the tracker's own verification log records on 13 December 2026 that "The EIP draft is 0x02-only. The Heze spec also accepts 0x01." Against the layer that enforces the rule, the row's claim was arguably never right — we read the wrong document for the question, and then that document went stale too.

**The change was on a page this row already cited, for eleven days.** CH-0141 is the EF's dated tracker, and its entry of 14 December 2026 says "The new EIP-8483 draft allows validators with 0x01 or 0x02 withdrawal credentials to register." Nobody re-read it.

**What that adds to the project's rule, and it is a new rule rather than an instance of the old one.** The repository already says a re-search reads the project's current head rather than only the sources a row cites, which guards against a source that has been retired. This case is the other failure: **a re-search also re-reads the row's own cited pages**, because a dated tracker changes under a fixed URL, and a citation that was right when taken is not a citation that stays right. Chasing the head would not have caught this any faster than re-reading CH-0141 would, so the two rules cover different gaps and neither replaces the other.

**One addition, not a correction:** the same specification refuses a registration from a validator that has initiated an exit, which the figure never mentioned and now does. It is a real trap for a staker, and leaving it out while rewriting that very box would have made the box correct but partial.

**One further addition the maintainer accepted:** the Izar fork specification's note that "withdrawal credentials can no longer be changed after the upgrade", so a 0x00 validator must switch to execution credentials with a non-zero execution address before it. It goes into `old_keys`, which is the claim it sharpens: EIP-8530 states the lock and Izar puts a deadline on it, and a deadline is something a staker can act on.

**Making room for it cost the rest of the cell its slack, and that is worth knowing.** `old_keys` renders as a single `<p>`, so the whole answer is one paragraph under the 80-word limit of [D60](#d60--short-paragraphs-everywhere-2026-12-11), and Ethereum's stood at 76 words before this. The addition took it to 121 and failed `tests/test_paragraph_length.py`; the surrounding prose was compressed to 79, losing no claim — "Validators that have not registered a post-quantum key" became "Unregistered validators", and the EF's two options keep both branches in fewer words.

**The next addition to this cell will not fit.** One word of margin is not a budget, and the constraint is structural rather than editorial: the renderer gives `old_keys` one paragraph where D60 asks for one idea each, and this cell now holds three. The options when it next comes up are to let `old_keys` render as paragraphs, as other prose fields do, or to add the first entry to the empty `EXCEPTIONS` table in that test. Neither was decided here, because neither belongs to a re-search of one row.

**Found, verified and deliberately out.** This list exists so the next re-search of this row meets these rather than rediscovering them, and so the next `as_of` is honest about what it did and did not absorb. None was judged wrong; each was judged not to earn its space.

- **The Izar fork carries 0x01 registrations over.** EIP-8483 says "Whether the migration fork carries over the registrations of validators that still have `0x01` credentials is left to that fork", and `upgrade_validators_to_izar` now applies every eligible self-registration without filtering on the credential prefix. So the EIP's open question has an answer in the development specification. Out because the row does not raise the question.
- **Consolidations and the sweep threshold share the 80-byte field.** A request whose first 32 bytes are zero is a consolidation, its other 48 bytes the target's BLS public key, carrying no PQ material and needing no proof of possession; a registration also carries a 2-byte sweep threshold. Out as a specification detail a reader does not act on.
- **Two consensus-specs releases postdate the previous `as_of`:** v1.7.2 of 23 December 2026 added PQ Orbit to Izar, and v1.7.3 of 24 December removed separate requests for voluntary exits and withdrawal sweep thresholds from the Izar development specification.
- **ACDC #194 agreed to stage Izar in two upgrades**, "starting with a fork that stops processing key registrations". This sits in CH-1112's title and not in the row's prose. The Izar beacon chain specification already removes `process_validator_pq_registration_request` and both registration lists, so the staging is visible in the code as well as in the call notes.

**The registration fee is unsettled, and the row says so rather than picking a side.** All Core Devs Consensus #194 chose a zero registration fee on 22 December 2026 and the draft still sets 0.0005 ETH and marks the value provisional. The site reports what the published document says and records the call as a fact about the state of the work; asserting zero would put the site ahead of the specification, which is the failure this entry exists to record.

**Alternatives considered:** correcting the row and leaving the figure, which D27 forbids, since a figure may not contradict the row it restates. Also leaving the consequence clause out along with the restriction it was attached to, which would have dropped a true and now broader statement because the sentence around it was wrong.

**Decided by:** a seat, as a correction forced by the source, with the team lead's reading of the consequence clause tested against the specification and confirmed. The exit condition was the team lead's call, as completing a claim the page already made. The credentials freeze was the maintainer's, who accepted it and declined the other two additions as not earning their space.

### D420 — A reference records that its source carries no revision date (2026-12-25)

**Decision:** CH-0142 now states that the EIP's page carries no revision date of its own, gives the repository's latest change to it, and quotes the credential rule with the dates of the two revisions that moved it. Its `accessed` date moves to 25 December 2026.

**Why:** the old title asserted "last changed 2026-12-10", which was both wrong by 18 December and unobtainable from the cited page. A reader who opened the link to check would have found nothing to contradict it, because there is nothing there to read.

**What this is for.** An eips.ethereum.org page shows a created date and a status and no revision date, so the page cannot tell a reader that the text moved under it. Recording that absence in the reference is what turns a silent staleness risk into a visible one, and it is cheaper than re-reading every pinned EIP.

**Alternatives considered:** pinning the citation to a commit, which the repository's own rule prefers for code. Rejected for the URL itself, because the row should link readers to the current text rather than to a snapshot, but the commit dates are named in the title so the history stays reachable.

**Decided by:** an assistant default, applied as a correction to a factually wrong reference.

### D467 — A security firm's incident report may be cited on the affected row, named and attributed; Bittensor's proof-based migration incident is recorded (2026-12-30)

**Decision:** this amends [D33](#d33--security-firms-references-no-page-2026-12-11). A security firm's incident report on a post-quantum mechanism may be cited on the affected row as a labelled third-party detail, but only when the project's own sources confirm the incident.

- The detail names the firm and attributes any figure to it.
- The project's own sources carry the facts; the firm's figure is attributed, never stated as the site's own.
- No other content of the report goes on the row: no addresses, no sale or flow figures beyond the one attributed.
- D33 stands for everything else: no page for a security firm, and explainers and service announcements still do not count.

**Applied to Bittensor** (Blockchains), from Opentensor's own sources: subtensor pull request 3606 (merged 30 December 2026), the V607 upgrade page, the migration design document and the pallet code at tag v604.

- **The migration answer stays "no", and its text is rewritten.** The proof-based route, which Bittensor's guide reserves for after the emergency brake, accepted unsigned proofs on mainnet without it, and six invalid bindings were made on 30 December 2026. Runtime 606 turns the route off, and runtime 607 clears the six bindings; binding signed by the account's own key still works.
- **A dated detail records the incident**, with the chain's halt read from the public RPC and GoPlus Security's figure of about $37 million attributed to it.
- **Old keys stay "Revoked"**, with one sentence added: governance cleared six invalid bindings by a runtime upgrade. A note on [D280](#d280--old-keys-are-labelled-with-ten-unranked-answers-not-a-graded-level-2026-12-21) records what this does and does not change.
- **A timeline entry for 30 December 2026** records the route turned off and the bindings cleared.
- **No level moves** on accounts or consensus. Nothing published touches the ML-DSA and Falcon wallets, signed bindings or the post-quantum block seals.
- **Node upgrades are held.** No 606 or 607 entry is added until a release tag exists or the chain shows the runtime: on 30 December the public chain was still stopped on runtime 604, although the pull request says 607 is deployed.

**Why:** the maintainer, 2026-12-30, in interview: "Do 2 and precise the security firm, change the rule". A firm's alert can be the first public account of an incident, and naming the firm lets a reader weigh the figure. The project's own record is still what the row states as fact.

**Alternatives considered:** leaving the firm out and citing only the project's sources; citing it unnamed as "a security firm"; waiting for an Opentensor post-mortem before touching the row.

**Decided by:** the maintainer, 2026-12-30 (the rule, the citation, the Old keys label and holding the node upgrades), in interview.

## Data and categories






### D299 — The exposed-keys page counts addresses, and says that one key set can stand behind several (2026-12-22)

**Decision:** the Bitcoin exposed-keys page keeps counting addresses. A note on the page names the two
P2SH addresses that publish the same three public keys, so a reader knows the count is of addresses and
not of keys. No second figure is added.

**Why:** a seat verified the shared-key claim and found it sharper than the review that raised it. Both
redeem scripts carry the same three keys in the same order, 2-of-3, and differ only by a four-byte
constant the script immediately drops. That is one wallet minting distinct addresses from one key set by
varying a dead tag, so the pattern has no natural bound — only addresses large enough to reach the top
100 are visible here.

The address count stays because it is reproducible from the chain for every row, and a key-set count is
not: six of the nine P2SH addresses publish no key in their redeem script at all. A headline figure that
cannot be derived for every row would cost the page the one property it is built on.

**Alternatives considered:** reporting both figures, which adds a number that cannot be derived
everywhere and needs its own re-measurement; counting key sets instead, which is closer to the effort a
quantum attacker faces and is the direction to revisit if the derivation ever becomes complete.

**Status:** decided by the maintainer on the seat's verification.

### D300 — The exposure file stores all 100 addresses, not only the exposed (2026-12-22)

**Decision:** the file stores the 51 unexposed addresses of the top-100 cohort beside the 49 exposed
ones, in the same shape. A refresh then re-reads all hundred at one tip and moves `as_of` and
`chain_height` with them.

**Why:** the build enforces that the exposed and not-exposed totals sum, and only the exposed side was
stored, so refreshing it alone would have shipped headline totals mixing two block heights. A seat hit
this and correctly refused to move the dates, putting its two re-read figures in sentences carrying their
own block instead. Storing both sides removes the reason for that restraint, and makes the unexposed set
checkable — which is where the next spend will come from.

**Alternatives considered:** keeping only the exposed rows, which makes every refresh need a decision
about the cohort; storing the unexposed addresses without balances, which keeps the totals in step but
leaves the not-exposed figure unrefreshable.

**Status:** decided by the maintainer; it unblocks [D301](#d301--the-exposure-figures-are-refreshed-at-each-snapshot-with-no-time-series-2026-12-22).

### D301 — The exposure figures are refreshed at each snapshot, with no time series (2026-12-22)

**Decision:** the cohort is re-read when the site's data is refreshed, and the figures are replaced. No
snapshot is stored and no trend is rendered.

**Why:** the review proposed keeping each measurement and showing exposed balance, inflows and newly
exposed addresses over time, which is genuinely informative — inflows to already-exposed addresses were
14,694 BTC in four days. It needs a storage shape and a read-volume decision that the API's unread terms
do not support yet. A refresh is about a hundred of our own reads; a series is that again at every
snapshot, kept for ever.

**Status:** decided by the maintainer. Revisit with the terms question, which is what bounds every read
volume on this page.

### D302 — The early-P2PK range stays ours, and an unreproducible figure is not cited (2026-12-22)

**Decision:** the page keeps its own 1.6–1.9 million BTC range for early P2PK. The tighter figure a
review derived from a 610-block stratified sample is not written on the page, not even attributed to the
review as its own measurement.

**Why:** this page's one property is that every figure is our own read at a stated block, citable with
the chain, the address, the height and the link. Reproducing the sample is roughly 2,500 requests against
an API whose terms are unread, and carrying a number we cannot reproduce would break that property even
with an attribution beside it — a reader cannot check it, and the page would stop being what it says it
is while still looking the same.

**Status:** rejected for now rather than wrong; the review's method is sound and the figure may well be
better than the range. Decided by the maintainer; a seat had already left the range alone on the same
reasoning.

### D303 — No "keys to break" column on the exposed-keys page (2026-12-22)

**Decision:** the page does not add a column giving the number of keys an attacker must break per row —
1 for single-key and Taproot, *m* for an *m*-of-*n* multisig.

**Why:** it ranks attack effort better than balance alone, which is the review's point and a fair one.
The cost is not small: a new required field on 49 rows, two code tables, about 150 further reads, and one
row that would stay blank because its spend has never been located. The same information now reaches a
reader through the shared-key note of [D299](#d299--the-exposed-keys-page-counts-addresses-and-says-that-one-key-set-can-stand-behind-several-2026-12-22)
and the per-row descriptions, which already say 3-of-5 or 3-of-15 where that is what the script holds.

**Status:** decided by the maintainer. Reconsider if the counting unit is ever revisited, since the two
questions are the same one.

### D298 — The Wrapped assets table asks about both key sets (2026-12-22)

**Decision:** the single status column becomes two layers, `reserve-keys` and `token-keys`. D156 defined
the category as "the keys that hold the reserves and that mint and redeem the token" — two key sets in one
sentence — and then gave it one column, so a row could only answer both at once.

**Why:** the page's own intro already named the two sets. A reader could not tell an issuer that has
published nothing for its Bitcoin reserves from one that has published nothing for its minting and admin
keys, and those are different risks with different owners: the reserve keys are the custodian's, the token
keys are the issuer's on each chain where the token lives.

Lombard is the row that proves it. Its reserve keys are `none` and its token keys `planned`: three dated
workstreams cover validator, Bascule and multisig keys, while its own 4 December post calls public-key
hiding "an interim measure" that needs "a suitable post-quantum spending path" Bitcoin does not have. One
column had to pick one of those answers.

**Applied:** all five existing rows were re-decided cell by cell rather than having their old level copied
across, and all five landed at `none` on both on their own merits — which is the honest result, and the
split's value for them is that two different absences stop being one sentence.

**Alternatives considered:** a third layer for whether reserve addresses are published, which was rejected
because it is not a level the legend can express; keeping one column and explaining the difference in
prose, which is what the page did and what no reader could compare across rows.

**Status:** supersedes the one-layer clause of [D156](#d156--a-wrapped-assets-page-2026-12-14) and nothing
else in it — in particular the FBTC clause stands. Follows the same reasoning as the Rollup proofs split
earlier the same day. Raised by the review, decided by the maintainer.

### D297 — A "scheduled" node upgrade needs something named, not only a dated aim (2026-12-22)

**Decision:** an entry on the Node upgrades page with status `scheduled` names a client release, a
protocol version, or a fork. A date a project is aiming at, with none of those three attached, does not
get an entry. The date still reaches readers through the row's milestone and the Timeline, which is
where an intention belongs.

**Why:** the page's worth is that *released*, *activated* and *scheduled* each mean something a node
operator can act on, and it confirms activations by reading the chain. A `scheduled` row that names only
a month tells an operator nothing to prepare, and it sits in the same column as rows that name a binary
to install.

The review that prompted this proposed four such entries — Solana for February 2027, Sui's consensus for
February 2027, Tempo for Q1 2027 and Aptos' consensus for Q1 2027 — all sourced to dated aims with no
release, version or fork named. The same rule is what admits the BNB Chain mainnet entry beside them: its
fork is Hooke, which is named, and its client is BSC Geth v1.8.3, which is released.

**Alternatives considered:** listing every dated aim, which would make the page a second timeline and
duplicate the one the site already has; listing none, which would drop a genuine scheduled fork an
operator must prepare for.

**Status:** applied in the same change that added the Aptos, Canton and BNB Chain entries, before this
entry was written — the seat applied the criterion and said so, which is why it is recorded. Decided by
the maintainer on the seat's finding. It does not supersede D236, which governs how the Timeline
highlights imminent dates; the two cover different pages.

### D293 — A software wallet may carry an upgrade path (2026-12-22)

**Decision:** `PATH_CATEGORIES` admits `software-wallets` beside `chains`, so a wallet row may carry an
ordered `path` with its required `old_keys`. Every other category still rejects one with an error.
Meteor is the first row to use it: add a post-quantum key, make it primary, revoke the old Ed25519 key.

**Why:** the steps a holder must actually take are this page's practical point, and until now they could
only be told in prose, which cannot be compared across rows. The three NEAR and TON wallets added on 22
December all have real move-funds sequences. The change is one line and no renderer change, because
`_upgrade_path` was never gated — only the validator was — and nine chain rows already prove the
rendering.

**Alternatives considered:** keeping the gate chains-only and leaving each sequence in prose and detail
bullets, which is where Meteor's three steps already sat; extending `LEGACY_KEYS_CATEGORIES` at the same
time, which was left for later so the page commits to one new field rather than two.

**Status:** this narrows nothing and supersedes no entry; it extends the chains-only rule set in
pq-provider-split-paths#D15. Raised by the software-wallets seat, decided by the maintainer. Note for
whoever writes the next one: a path step's `layer` must be one the category itself declares, so on this
page the steps carry `status`, not `accounts`.

### D291 — The Oracles page grades first-party data providers, not messaging layers (2026-12-22)

**Decision:** LayerZero and Wormhole leave the Oracles page. It grades providers that source a fact
from off the chain and publish it on-chain under their own signing keys; those keys are what the page
is about. The page's title narrows from "Oracles and cross-chain messaging" to "Oracles", its
`nav_line` drops "messaging", its intro's first sentence drops "and cross-chain messaging protocols",
and the two gaps that were only about LayerZero's signatures go with the row.

**Why:** the maintainer asked for the two rows to be checked before removal, and the check went
against the obvious answer. Both products do serve attested on-chain data to contracts: Wormhole's
Queries page names "prices, rates, and liquidity" among what it returns and lists oracle networks such
as Pyth as consumers of it (OR-0030), and LayerZero's lzRead lets contracts "pull external state data
from other blockchains" (OR-0031). So "they are not oracles" would have been false on the site.

What is true is narrower: neither sources facts from off the chain. They relay what another chain
already says, attested by the very quorums graded on the Bridges page — Wormhole's Guardians at a 2/3
quorum, LayerZero's DVN set. An Oracles row for either would restate its Bridges row with the same
keys, the same scheme and the same migration, and nothing new to read.

**Alternatives considered:** keeping both rows, rewritten to say they are graded on Bridges, which
leaves two rows restating another page; deleting them silently, which tells a reader who looks for
Wormhole nothing. The maintainer asked that the page say why they are absent, so the intro now carries
a scope paragraph naming both, with each product's own documentation cited, so the question is not
reopened later from the same starting point.

**Status:** this narrows the page the maintainer created; it also resolves a disagreement that predates
it, between `CATEGORY_TITLES["oracles"]` ("Oracles") in the navigation and the page's own longer title.
Decided by the maintainer on a seat's finding, after the seat read each product's current documentation
and LayerZero's V1 interfaces.

### D262 — A node upgrade's version links to the release it names, wherever the project publishes it (2026-12-19)

- **Decision:** a node-upgrade row's version is a link to the release that carries it. The target is named by a `release_ref`, which must be one of the row's own references, so the link and the citation can never drift apart.
- A project that does not publish on GitHub links to its own release page. **31 of the 42 rows link; no marker distinguishes the two kinds of destination**, because a reader wants the release, not its host.
- The build refuses a `release_ref` that is not among the row's references, a URL with no path of its own (a site's front page), and a github.com URL that is not one release's own page. **For a non-GitHub URL the tag-matches-version rule does not apply** — there is no tag to read — and what stands behind those six instead is that each page was read and found to name the version.
- The warning baseline moves from 177 to **178**.
- **Why:** a version string the reader cannot follow is a claim they must take on trust. The release page is where the change is described in the project's own words, which is what this site asks of every other cell.
- **Why no marker:** a badge saying "not GitHub" would describe our plumbing rather than the source, and would read as a caveat about a release page that is the project's own.
- **Why the baseline moved:** `NP-0004` now shares a URL with an entry of `references/chains.json`, because the correction below reached the same canonical URL another category had already recorded. **That is two files agreeing, not a defect** — twenty-two references in these files already carry the same duplicate-URL warning. Holding 177 would have meant deleting one of two true citations, so the number moved instead.
- **The eleven unlinked rows are not unlinked for want of looking:** nine name a protocol version, fork, genesis or feature phase rather than a software release, and two are scheduled and unshipped.
- **Five references pointed at renamed repositories** (`opentensor/subtensor` to `RaoFoundation/subtensor`, `theQRL/go-zond` to `theQRL/go-qrl`). They were corrected by reading each page at its new URL and confirming it still carries the release the row describes, so the accessed date is a real reading and not a stamp. No row's claim needed adjusting.
- **Alternatives considered:** a plain URL field, refused because it could then contradict the row's own citation; GitHub releases only, which would have left six projects' versions unlinkable for publishing elsewhere; marking non-GitHub links, as above; dropping a duplicate reference to hold the warning count, refused as above.
- **Decided by:** the maintainer settled that off-GitHub projects link to their own release pages and that the five renamed repositories be fixed in the same change; the field design, the build checks and the 178 baseline are assistant defaults.

### D263 — RGB joins Bitcoin layers, and a Bitcoin layer need not be a chain (2026-12-19)

- **Decision:** RGB is a fifth row on the Bitcoin layers page: user funds `none` with the day it was searched, peg `na`.
- The page's test no longer requires every row to have a row on the Blockchains page. It requires that a chains link, where a row has one, resolves both ways, and asserts that the four chain-backed rows still carry theirs.
- **Why `none` for user funds:** RGB's own consensus names no signature scheme and adds no further quantum-vulnerable cryptography of its own — its two security assumptions are a collision-resistant hash function and a secure seal protocol. What moves state is the ordinary Bitcoin signature over the sealed output, because a transition is valid only once a witness closes the seals its inputs name, and on Bitcoin that witness is the spending transaction. So the row neither inherits Bitcoin's answer nor differs from it: **RGB has no answer of its own to inherit**, which is the finding rather than a gap in the research.
- **Why `na` for the peg:** there is no peg. Assets bind to outputs their owner already holds — no federation, no signer set, no BTC held for the layer. Lightning reaches `na` by a different route (see [D117](#d117--a-bitcoin-layers-page-2026-12-13)).
- **Why the test changed:** RGB cannot have a Blockchains row. It has no accounts and no consensus of its own, because state lives with the counterparties and Bitcoin carries only a commitment, and accounts and consensus are what that page records. **The old invariant held because the first four rows happened all to be chains, not because being a chain was ever required of a Bitcoin layer.** A layer is defined by what it settles on, not by having a chain.
- **On the hash function:** it is fixed by the consensus version rather than configured per contract. The standard names it in prose among the things a contract's codex fixes, but the formal codex carries a field order and no hash or seal field, and the appendix that would specify commitments is an empty heading. Changing it is therefore a consensus change, and the roadmap states no consensus-breaking version is planned. **An earlier draft called it a codex parameter; that was wrong and the citation was corrected with it.**
- **Alternatives considered:** `not-covered` for user funds, refused because the protocol does make a statement about its cryptography, just not the one a signature column expects; grading from the implementation's tagged SHA-256, kept to a row detail citing the code rather than asserted as the standard's claim; dropping the chains-link test, refused because it still catches a broken link on the four rows that have one.
- **Decided by:** the maintainer settled the test relaxation; the two levels and the row's wording are assistant defaults, reviewed against the standard and the reference implementation.

### D261 — CDN and edge becomes a category, with a country column and a customer-action column (2026-12-19)

- **Decision:** a new CDN and edge (transport) category, with four layers in the order a request travels them — visitor to edge, inside the network, edge to origin, post-quantum authentication. It uses the site's nine levels, not a legend of its own.
- Two columns beside the layers hold facts about the company rather than a status: **Customer action** (default, opt-in or not available) and **Country (headquarters)**. Neither carries a status badge, so neither can be read as a level (see [D92](#d92--a-status-is-a-shape-and-a-word-never-colour-alone-2026-12-09)).
- The category sits in a sixth navigation section, Transport and edge, of which it is the only member.
- A provider with nothing published earns a row with a dated absence; a provider whose own domain no longer resolves does not.
- **Why:** many exchanges, custody vendors and wallets serve their sites and APIs through a CDN, and their post-quantum TLS comes from that provider by default rather than from their own migration work. The page makes that visible, and its scope statement makes it un-misreadable: a status here protects connections against harvest-now-decrypt-later and never changes a custody, wallet or exchange status.
- **The country column is a deliberate asymmetry with [D260](#d260--staking-providers-become-a-category-of-their-own-2026-12-19),** which has no country field. Transport is the layer where outsourcing and data-residency rules bite, because a site's traffic crosses a third party's network. This is the only page on the site carrying jurisdiction. The page states that the legal entity serving a customer, and the country the traffic is handled in, may both differ from the headquarters, and that the column does not answer an outsourcing obligation: the contract does.
- **Customer action is a column, not a level**, because a leg a customer must switch on is still live. Putting it on the ladder would have made the ladder say two things at once, and made a CDN row incomparable with every other row on the site.
- **Alternatives considered:** the source report's own five-symbol legend, refused because a CDN row must be comparable with every other row; folding opt-in into the levels, as above; placing the category under Custody, keys and exchanges, refused because a reader meeting a CDN row among the custodians would read it as one more key-holding vendor; excluding the category from the home totals, not taken, since marking all four layers secondary renders every row as "not recorded".
- **A tier named in a dated announcement is what the cell says** (added 2026-12-19, with Akamai's row). Every dated Akamai statement names Enhanced TLS; a later post describes the platform without naming a tier. The cell names Enhanced TLS, so a Standard TLS reader is not misled, and the level is not reduced — **an absence of mention is not a published restriction**. That is the line between Akamai's `live` and Cloudflare's `partly-live`, where the restriction is stated and still in force.
- **A provider whose own domain does not resolve gets no row** (added 2026-12-19). Edgio is recorded in the page's intro, not as a dated absence and not as a gap: `none` means a provider we found, searched, and found nothing published for, and a dated "no published plan found" would assert that a company still trading has published nothing. It is not a gap either, because every gap must cite a published reference and an absent company has none.
- **Decided by:** the maintainer settled the category, the nine levels, the customer-action column, the country column and the provider scope; the section placement, the four layer names, the level grading, the Enhanced TLS wording and Edgio's treatment are assistant defaults.

### D260 — Staking providers become a category of their own (2026-12-19)

- **Decision:** a new Staking providers category, with three layers of its own — validator keys, registration and chain support — and four rows: Kiln, Figment, Everstake and Chorus One.
- No country field on any row. Every level ships as `none` with the day it was searched, and a test holds that ceiling.
- A firm's custody model is a row note, not a level: it is descriptive, and it decides whether registration is the firm's to attempt at all.
- A provider row is added when it has something to record, sourced or deliberately absent, never to lengthen the list.
- **Why:** the firms that operate validators for other people were on no page of the site, and Staking and restaking cannot hold them. Its two layers are protocol and staked, and a provider defines no protocol, so that column would be empty on every row.
- The category earns its place on a question with a different answer per firm: post-quantum registration is sent from the execution address in a validator's withdrawal credentials, and only 0x02 validators may register, so in non-custodial staking the operator cannot register the validators it runs.
- **Alternatives considered:** rows in Staking and restaking, which breaks its two-layer legend; splitting that page into protocols and providers, which churns 13 coherent rows, their URLs and their `as_of` dates to solve what a new page solves without touching them; dropping the two rows whose custody cells the first proposal left unsourced, resolved instead by sourcing all four.
- **A correction worth recording:** the plan this was built to expected two custody models to be unpublished and said to write them as dated absences. Both are published, in the firms' own terms of service. Writing "not published" over a statement a firm makes about itself is the same fault as an unsourced claim, inverted, and a dated absence may not be written where a source exists (see [D253](#d253--a-dated-absence-may-not-be-republished-without-re-checking-it-2026-12-18)).
- **Decided by:** the maintainer settled the four rows, the absent country field and the dated-absence wording; the layers, the boundary paragraph and the level ceiling are assistant defaults built to the approved plan.

### D5 — Market-cap order from CoinMarketCap, the rank only (2026-12-10)

- **Decision:** the Blockchains table is ordered by CoinMarketCap's market-cap rank, with the attribution "Data provided by CoinMarketCap.com". Only the rank is shown, no price, market cap or volume. The rank file is kept outside the repository; ranks reach the repository only inside the built `docs/`.
- **Decided by:** the maintainer ("To rank the blockchain you can use coinmarketcap … we don't show the data directly (only the ranking)"). The storage rule was an assistant default, accepted. Plan D5.
- **Why:** the maintainer asked to order chains by market cap. CoinMarketCap's terms allow this display for a non-commercial site, with attribution, and limit storage and redistribution of its data.
- **Alternatives considered:** a CoinGecko snapshot (its terms require stored data to be refreshed every 24 hours); DefiLlama (its terms forbid republishing without permission; a TVL order was briefly chosen, then dropped); KyberSwap (no ranking); CoinPaprika (its terms forbid storing and republishing); no published rank (chosen for a few hours, then replaced by this).
- **Status:** done on 2026-12-12 for the chains already on the site.

### D8 — Algorithm families described (2026-12-10)

- **Decision:** each of the eight algorithm families has a short description under its heading, from a data file, reviewed by a cryptography review.
- **Decided by:** the maintainer asked for it; the data file was an assistant default, accepted. Plan D8.
- **Why:** the maintainer: "a short description of each category algorithm (lattice based, hash based, …) under its section".

### D9 — Security research on each algorithm page (2026-12-10)

- **Decision:** each algorithm page has a "Security research" section: dated papers, advisories and news on its security, newest first, each with one sober sentence and references, or "No published security result found (searched date)".
- **Decided by:** the maintainer asked for it; the format was an assistant default, accepted. Plan D9.
- **Why:** the maintainer asked for "a section regarding paper, blog post and news about the security of these algorithms".

### D11 — New entities from primary sources (2026-12-10)

- **Decision:** Blockdaemon, Kaleido, Securosys and Plume are always listed, at none with the search date when they publish nothing on post-quantum. Others enter only with a primary source from the entity on post-quantum: at most six more custody, MPC or HSM providers, and the chains built for post-quantum security that were missing.
- **Decided by:** the maintainer named the entities; the caps were an assistant default, accepted. Plan D11.
- **Why:** the maintainer asked for these providers and chains, and for a check of other candidates.

### D11b — The top 50 chains (2026-12-10)

- **Decision:** the chain list covers every coin in CoinMarketCap's top 50 that is a chain's own currency. A token on another chain (a stablecoin, a wrapped asset, an exchange token) does not count.
- **Decided by:** the maintainer ("Top 50 chains", then the CoinMarketCap source). Plan D11b.
- **Why:** the maintainer asked to add more chains from a ranking source.
- **Alternatives considered:** top 30; top 100.
- **Status:** on 2026-12-12 the maintainer chose to do the rank column first ("only step one"); adding the missing top-50 chains is a later batch.

### D12 — A Smart-contract wallets category (2026-12-10)

- **Decision:** a new category "Smart-contract wallets": Safe always listed, plus at most seven other smart-contract or account-abstraction wallets with a primary source on post-quantum. Its intro says why their path differs: the contract can verify a post-quantum signature before the chain adds one.
- **Decided by:** the maintainer ("New category"); the cap was an assistant default, accepted. Plan D12.
- **Why:** the maintainer asked for Safe and other smart wallets.
- **Alternatives considered:** a place inside Software wallets.

### D24 — The ranking comes last (2026-12-10)

- **Decision:** everything that needs CoinMarketCap data runs as the last phase, so the site could be built, checked and pushed unranked first.
- **Decided by:** the maintainer. Plan D24.
- **Why:** private reason, not recorded here.

### D28 — The rank script lives outside the repository (2026-12-11)

- **Decision:** the script that turns CoinMarketCap listings into the rank file left the repository, with its fixture and two tests. The repository keeps the rank-file format rule and the checks that no market data is committed.
- **Decided by:** the maintainer, from the recommended option. Plan D28.
- **Why:** private reason, not recorded here.

### D29 — A page on what the classical schemes rest on (2026-12-11)

- **Decision:** an "assumptions" page under the algorithms compares the classical schemes (ECDSA, RSA, BN254 and others): what each rests on, the designed level, the best published estimates, known pitfalls and what a break exposes. Columns that were our own judgments ("safe until", status flags) were dropped.
- **Decided by:** the maintainer asked for the page and chose its own page over a section. Plan D29 and D30.
- **Why:** the maintainer asked for a page on "the current state of weakness/supposition regarding current security algorithms: ecdsa, rsa, bn254".
- **Alternatives considered:** a section of the algorithms index.

### D31 — A Privacy protocols category (2026-12-11)

- **Decision:** a "Privacy protocols" category with two layers, soundness and privacy (Tornado Cash, RAILGUN, Privacy Pools, Privacy Boost, Privacy Cash, Tacit, The Interfold). Privacy chains such as Aztec and Zama stay on Blockchains, cross-linked. Rows are chosen by usage and post-quantum relevance; usage figures only choose and are never shown. Umbra and stealth addresses get a gap line, no row.
- **Decided by:** the maintainer asked for the category and chose placement, selection and the Umbra option. Plan D31 and D32.
- **Why:** the maintainer asked to add privacy protocols, focusing on the most used ones.
- **Alternatives considered:** moving privacy chains into the new category; a row for Umbra.

### D33 — Security firms: references, no page (2026-12-11)

- **Decision:** security firms appear only through their own post-quantum work (research, tool, audit, finding on post-quantum code, migration guidance), as timeline entries and references, with no page of their own. Explainers and service announcements do not count.
- **Decided by:** the maintainer ("Own PQ work"). Plan D33.
- **Why:** the maintainer: add them "only if they bring something".
- **Status: amended on 2026-12-30 by [D467](#d467--a-security-firms-incident-report-may-be-cited-on-the-affected-row-named-and-attributed-bittensors-proof-based-migration-incident-is-recorded-2026-12-30).** A firm's incident report on a post-quantum mechanism may now be cited on the affected row as a named, attributed detail, when the project's own sources confirm the incident.

### D34 — A Quantum computers page (2026-12-11)

- **Decision:** a top-level "Quantum computers" page in the navigation: hardware milestones, falling resource estimates for RSA-2048 and 256-bit elliptic curves, and expert surveys against official deadlines, in tables only. Each estimate keeps its paper's own error model; our own comparisons were dropped.
- **Status: the "tables only" rule was dropped on 2026-12-17** by [D201](#d201--the-quantum-page-is-no-longer-tables-only-2026-12-17). The rest of this entry stands: the page's place in the navigation, its three subjects, each estimate keeping its paper's error model, and no comparisons of our own.
- **Decided by:** the maintainer asked for the section and chose a top-level page with tables only. Plan D34.
- **Why:** the maintainer asked for a section on the current state of quantum computers.
- **Alternatives considered:** a Learn lesson; a static chart of qubit estimates by year.

### D36 — Timeline periods (2026-12-11)

- **Decision:** the timeline gets the periods "Before 2025" (relevant history only), "2025" and "January–June 2026", next to the existing month groups. Each drafted event was re-checked against its source.
- **Decided by:** the maintainer asked for it; the rendering was an assistant default, accepted. Plan D36.
- **Why:** the maintainer asked for sections for 2025, for January to June 2026, and for relevant events before 2025.

### D37 — Signature sizes compared (2026-12-11)

- **Decision:** one table on the algorithms index compares public key and signature sizes, from structured data shared with each algorithm page. Hash-based schemes show only the parameter sets the chains on the site use. Sizes not printed in a standard say so rather than show a figure of our own. A "Key exchange (KEM) sizes" table was added on 2026-12-12.
- **Decided by:** the maintainer asked for the table and chose the parameter sets; the layout and the KEM table were the assistant's proposals, accepted. Plan D37.
- **Why:** the maintainer asked for "a comparison table of the different signature size", then asked whether key sizes were covered.
- **Alternatives considered:** every SP 800-208 parameter set.

### D41 — Infrastructure and Chain support columns (2026-12-11)

- **Decision:** provider categories get two layers. Infrastructure: the post-quantum cryptography the product itself offers or uses (HSM firmware, MPC protocols, key management, backups, TLS). Chain support: custody of assets on a post-quantum chain, or signing post-quantum transactions. A key-technology label (HSM, MPC, both, not disclosed) comes only from the provider's own source.
- **Decided by:** the maintainer, from the recommended option; built in version 3 at the maintainer's choice. Plan D41.
- **Why:** a single column could not tell a provider with a proof of concept from one that runs a post-quantum chain in production.
- **Alternatives considered:** a stage tag on the single column; splitting only the partial level.

### D43 — A Centralised exchanges category (2026-12-11)

- **Decision:** a "Centralised exchanges" category with the same two columns as custody ([D41](#d41--infrastructure-and-chain-support-columns-2026-12-11)), built from the exchanges' own blogs and documentation first. The same renderer serves custody, MPC, HSM and KMS, enclaves and exchanges.
- **Decided by:** the maintainer chose the two columns. Plan D43 and D50.
- **Why:** not recorded.
- **Alternatives considered:** a single status column.

### D44 — Exchanges chosen from DefiLlama's CEX list (2026-12-11)

- **Decision:** about 15 of the largest exchanges plus any exchange with published post-quantum work. The ranking only selects and is never shown; the selection record stays outside the site.
- **Decided by:** the maintainer. Plan D44, amended the same day.
- **Why:** CoinMarketCap's exchange ranking, the first choice, turned out not to be usable.
- **Alternatives considered:** CoinMarketCap's exchange ranking (chosen first); CoinMarketCap's exchange map ordered by volume; a hand list; leaving exchanges out.

### D45 — Coinbase in both categories (2026-12-11)

- **Decision:** Coinbase gets a row on the exchanges page and Coinbase Custody keeps its custody row, each linking the other. A fact is stated in one row only.
- **Decided by:** the maintainer, from the recommended option. Plan D45.
- **Why:** Coinbase is both an exchange and a custodian.
- **Alternatives considered:** Coinbase only in custody, with a gap line on the exchanges page.

### D47 — Custody split into three categories (2026-12-11)

- **Decision:** the custody page becomes Custody providers, MPC & wallet infrastructure, and HSMs & cloud KMS. Firms that fit two groups were assigned as proposed: Fireblocks to MPC & wallet infrastructure; BitGo and Taurus to Custody providers.
- **Decided by:** the maintainer. Plan D47.
- **Why:** the maintainer: custody providers "should have their own category".
- **Alternatives considered:** Fireblocks and Taurus both in MPC; a row in each group for the three firms.

### D48 — Secure enclaves and secure elements (2026-12-11)

- **Decision:** a category for trusted execution environments and secure elements: those the site's other rows name, plus the major vendors, about 12 to 14 rows: Intel, AMD, Arm, AWS Nitro, Apple, Google Cloud and Azure; Infineon, NXP, STMicroelectronics and Microchip. One layer, Infrastructure; chain support n/a.
- **Decided by:** the maintainer. Plan D48.
- **Why:** the maintainer asked where secure enclave providers could go.
- **Alternatives considered:** only the enclaves the site's rows name; a wider list of about 20.

### D49 — Custody depends on post-quantum HSMs and MPC (2026-12-11)

- **Decision:** the custody intro states, from sources that say it, that HSM signing needs a post-quantum signature in the HSM firmware and MPC signing needs a threshold protocol for each post-quantum signature family. It cites NIST's threshold call (IR 8214C). Gap lines give counts computed from the data.
- **Decided by:** the maintainer raised the point; the wording was the assistant's, reviewed. Plan D49.
- **Why:** the maintainer: custodians that rely on HSMs need HSMs that support post-quantum algorithms, and with MPC "you need to have a MPC protocol for post quantum algorithm".

### D53 — What each algorithm is used for (2026-12-11)

- **Decision:** in provider categories, a structured list says for each algorithm its purpose (transaction signing, key exchange, encryption of data or backups, key wrapping, firmware signing, attestation, key generation in an HSM, or "purpose not stated"), its status and its references. Chains keep their layers, which already say what each algorithm protects.
- **Decided by:** the maintainer raised the problem; the fixed vocabulary was the assistant's proposal, accepted. Plan D53.
- **Why:** the maintainer: for Taurus "it is not clear for what these algorithms are used, same confusion for other providers".

### D86 — Hong Kong guidance (2026-12-11)

- **Decision:** the guidance page adds the Hong Kong Monetary Authority (banks) and the Digital Policy Office (government). The 2030 HKMA date is a readiness target, not a migration deadline; HKCERT appears as advice only.
- **Decided by:** the maintainer asked for Hong Kong.
- **Why:** not recorded beyond the request ("could be nice to add Hong Kong").

### D87 — Entries added at the maintainer's request (2026-12-11)

- **Decision:** rows added on request are researched from primary sources like the others and may land at none with the search date. Added this way: Coinbase Smart Wallet, ZenGo, the PQ1 hardware wallet, Bitpanda (exchange and custody), THORChain, Privy, Tempo. Cake Wallet was researched and then deferred.
- **Decided by:** the maintainer, for each row.
- **Why:** each was the maintainer's request; for Cake Wallet, "Don't do cake wallet for the moment", with no reason recorded.

### D88 — TEE as a key technology (2026-12-12)

- **Decision:** the key-technology label gains "TEE (secure enclave)" and the combined "MPC + TEE". Privy uses TEE; Silence Laboratories, Crypto.com and Bybit use MPC + TEE, as their own sources state.
- **Decided by:** the maintainer.
- **Why:** Privy's keys are split and rebuilt only inside an enclave, which is neither MPC nor an HSM, and three other rows' sources say their MPC runs inside enclaves.

### D89 — Permissioned ledgers; Canton stays on Blockchains (2026-12-12)

- **Decision:** a "Permissioned ledgers" page holds Hyperledger Besu and Corda. Canton stays on Blockchains, and the new page links its row. Hyperledger Fabric and GoQuorum are listed as "not yet assessed", with no level.
- **Decided by:** the maintainer chose the page and its name, then decided that Canton stays on Blockchains.
- **Why:** the maintainer asked whether Besu and Corda were "private blockchains (not to confuse with privacy)"; "Permissioned" avoids the confusion. Canton Network calls itself a public layer 1.
- **Alternatives considered:** moving Canton to the new page (chosen first); rows for Besu and Corda on Blockchains.

### D90 — Staking, new chains and gaps from the first external review (2026-12-12)

- **Decision:** a "Staking & restaking" category with Lido, EigenLayer and Babylon, and the chains Celestia, Injective and Linea; Ink was added in the same batch. Four new groups of gaps: exposed and dormant coins with harvest-now-decrypt-later privacy; stateful and non-NIST signatures versus HSMs; key derivation and enclave attestation; published contingencies and a regulator's deadline. The review's small fixes were applied.
- **Decided by:** the maintainer, choosing among the review's proposals.
- **Why:** the review proposed them, and the gaps were buildable from sources the site already cited.
- **Alternatives considered:** the hardware-wallet backup gap was left out, since no search was done for it.

### D91 — Second external review: data points (2026-12-13)

- **Decision:** Hyperliquid stays none, with the reason in the cell (a stated priority with no scheme or component). Avalanche consensus stays none: the Warp messages whose BLS signatures would be replaced are not block consensus. New gaps are added only from primary sources. The admin-keys gap is skipped. The seven HSM or KMS vendors and fifteen custodians it suggests are researched in a separate run.
- **Decided by:** the maintainer, accepting the assistant's recommendations ("good for all point").
- **Why:** the admin-keys gap had only a homepage as its source. The vendor and custodian candidates came with no sources, so each needs its own research.

### D108 — HSM, KMS and custodian rows from the second review (2026-12-13)

- **Decision:** five rows join the HSMs and cloud KMS page and seven join Custody providers, each built from the vendor's own sources:
  - Marvell LiquidSecurity, in production: a FIPS 140-3 certificate lists ML-DSA and ML-KEM;
  - IBM Crypto Express, in production: public documentation for a released product;
  - Alibaba Cloud KMS, testing: a beta module sold only in mainland China;
  - HashiCorp Vault, in production: listed as key management software, not an HSM (removed, see D112);
  - Oracle OCI Vault: none;
  - custodians: Ripple Custody (infrastructure none, chain support research), and Fidelity Digital Assets, Sygnum, BNY, AMINA, Zodia Custody and Komainu, all none.
- **Decided by:** the maintainer approved researching the review's candidates; the levels are the assistant's reading of each vendor's sources under the site's rules, to be checked by the maintainer.
- **Why:** the review named the candidates without sources, so each row needed its own research before it could appear.
- **Alternatives considered:** not added yet:
  - Eviden Trustway Proteccio and YubiHSM 2: the only detailed sources are brochures or release notes not read, and downloading them needs the maintainer's approval;
  - Hex Trust, Cobo, Ceffu, Liminal, Utila and Cordial Systems: not researched within the page budget;
  - Gemini and Kraken: already on the Exchanges page.

### D112 — The HSM page lists only providers of an HSM (2026-12-13)

- **Decision:** the HSMs and cloud KMS page lists only vendors that provide an HSM, or a cloud key service whose keys an HSM protects. HashiCorp Vault, key-management software with no HSM of its own, is removed, and the page intro states the rule.
- **Decided by:** the maintainer.
- **Why:** a vendor that does not provide an HSM does not belong on a page about HSMs.
- **Status:** replaces the HashiCorp Vault row of D108.

### D113 — A page for software key management and PKI (2026-12-13)

- **Decision:** a new page, "Software key management & PKI", lists secrets managers, encryption-as-a-service and certificate authorities. It has three columns: keys for signing and encryption, certificates, and the TLS transport. Whether keys can sit in an external HSM goes in each row's details. The first rows are HashiCorp Vault and OpenBao; EJBCA and smallstep come next, then the others the pre-analysis names. Only the repositories of products that get a row are stored locally.
- **Decided by:** the maintainer, choosing among options in an interview, after a pre-analysis of the candidates.
- **Why:** the HSM page lists only HSM providers (D112), yet software such as Vault ships post-quantum keys and certificates and often sits in front of an HSM. Three columns keep the table readable on phones.
- **Alternatives considered:** a row with a "software" tag on the HSM page; five columns (signing, encryption, PKI, TLS, HSM-held keys); two columns; all nine open-source products at once; storing all ten repositories now.
- **Levels of the first rows (assistant default, for the maintainer to confirm):** both "keys" cells are partly live, because each product ships post-quantum signing keys but no ML-KEM encryption key. Vault's are also Enterprise-only and were released as experimental. Judged on signing alone, both cells would be in production.
- The HSM page links to the two rows, so a reader looking for Vault there finds it.

### D109 — Two corrections found while checking the review's sources (2026-12-13)

- **Decision:** the Monero row no longer says the roadmap calls Jamtis post-quantum. The Aztec detail now quotes Aztec's October post for its "by default" claim about harvest-now-decrypt-later.
- **Decided by:** assistant, as a source correction.
- **Why:** the live Monero roadmap lists "Seraphis codebase & Jamtis" as upcoming and never uses the words post-quantum; Jamtis's post-quantum privacy comes from its author's own specification. The Aztec wording came from a different post than the one cited.

### D116 — Abelian and Aptos rows corrected from their code and proposals (2026-12-13)

- **Decision:** the Abelian and Aptos rows are corrected from the projects' own repositories, cited at pinned commits.
- Abelian: the PQRingCT library has a commit on the genesis date, PQRingCTX was created from it in November 2023, and today's node requires both, so the row no longer says PQRingCTX has run since genesis. Spends from pseudonym addresses use a plain lattice signature that shows the coin, its key and its amount, so the ring signature covers full-privacy addresses only. Amounts are encrypted with Kyber768 round 3 through liboqs, not with ML-KEM.
- Aptos: the signature size is 7,856 bytes; AIP-137 does not yet name its feature flag; mainnet has priced SLH-DSA signatures since v1.41, but no mainnet proposal up to 1 December 2026 switches the accounts on. The address and rotation claim now cites AIP-55, and "hybrid MultiKey accounts" is removed, since no AIP states it. The milestone says the vote rests on X and media sources.
- The levels do not change: Abelian accounts stay in production, Aptos accounts stay in testing.
- **Decided by:** the maintainer, after the resource reviews of the two projects' repositories found the differences.
- **Why:** the earlier texts went further than their cited sources; the code and proposals are primary sources and settle these points.

### D110 — RedJubjub and RedPallas join the closed list of algorithms (2026-12-13)

- **Decision:** the two RedDSA signatures get algorithm pages and assumption rows, and Zcash's "signatures today" lists them next to ECDSA.
- **Decided by:** the maintainer approved the review point; adding to the closed list is a plan change, recorded here.
- **Why:** Zcash's shielded Sapling and Orchard spends are authorised with them, so a row that showed only ECDSA was incomplete.
- **Status:** amended by [D138](#d138--ecdsa-p384-joins-the-closed-list-of-algorithms-2026-12-14), which adds `ecdsa-p384`.

### D111 — A row with no checked channel leaves the field out (2026-12-13)

- **Decision:** a new row gets an X handle or blog link only when one was checked; otherwise the `channels` field is left out, as for Bitpanda Enterprise.
- **Decided by:** assistant default.
- **Why:** a guessed handle could point readers to the wrong account.

### D117 — A Bitcoin layers page (2026-12-13)

- **Decision:** a new page, "Bitcoin layers", sits right after Blockchains in the menu. It rates Lightning, Liquid, Rootstock and Stacks in two columns: who holds user funds, and who holds the peg to bitcoin. Lightning, Liquid and Rootstock also get rows on Blockchains, tagged "Bitcoin layer" so the Layer 2 filter shows them, and each row links to its twin on the other page.
- **Decided by:** the maintainer, choosing "both" between a section of Blockchains and a page of its own.
- **Why:** a Bitcoin layer has two separate exposures, the user's keys and the federation or signer set that holds the peg; one accounts cell cannot show both.
- **Alternatives considered:** rows on Blockchains only; a page only; peg rows on Cross-chain bridges (left out: a peg is not a bridge between two chains).

### D118 — Coverage from the second review: 24 chains, six custodians, the admin-keys gap (2026-12-13)

- **Decision:** Blockchains gains 24 rows (the 21 chains the second review listed, plus Lightning, Liquid and Rootstock from D117), for 75 in all. A chain gets a CoinMarketCap id only when its own coin is in that day's top 200; the others carry none, as before.
- Hex Trust, Cobo, Ceffu, Liminal, Utila and Cordial Systems join the two custody pages. A vendor that holds assets for its clients goes on Custody providers; one that sells MPC or wallet software and holds nothing goes on MPC & wallet infrastructure.
- A new gap says that upgrade, pause and treasury keys of protocols and DAOs are classical multisig or single keys, which account migration does not cover. Eviden Proteccio and YubiHSM stay out until their documents are read.
- **Decided by:** the maintainer, choosing all 24 chains and all six custodians in an interview; the custody-versus-MPC rule is an assistant default the maintainer accepted.
- **Why:** these were the largest omissions the second review found, and the admin-key exposure was on no page.

### D119 — Starknet rows corrected from its code and docs (2026-12-13)

- **Decision:** the Starknet rows on Blockchains, Cross-chain bridges and Rollup proofs are corrected from Starknet's own repositories, cited at pinned commits. Version 0.14.1 moved compiled class hashes from Poseidon to Blake2s; the state is still committed with Pedersen hashes, so the row no longer says Pedersen was replaced.
- The proof checked on Ethereum is a Stone proof at the root of the recursion, and StarkGate's Ethereum side is guarded by classical keys; its withdrawal limit is off unless switched on.
- StarkWare's roadmap plans to move the state commitment to BLAKE2 in 2027; the rows keep that plan beside the Pedersen finding (P2 correction).
- **Decided by:** the maintainer, after the resource review of Starknet's repositories.
- **Why:** the earlier text went further than its source; the code settles it.

### D125 — Two rows on Privacy protocols: Seal and the STRK20 pool (2026-12-13)

- **Decision:** Privacy protocols gains Mysten's Seal and Starknet's STRK20 privacy pool, each from its own code and docs.
- **Decided by:** the maintainer.
- **Why:** both keep data encrypted on chain with classical keys, so a later quantum computer could read what is stored today.

### D138 — `ecdsa-p384` joins the closed list of algorithms (2026-12-14)

- **Decision:** a new scheme id `ecdsa-p384` gets its own algorithm page and is used on the Base row, where AWS Nitro's attestation on P-384 registers enclave keys.
- Its quantum cost is an estimate (Roetteler and others); its classical cost is about 2^191.8 operations (SafeCurves).
- **Status:** amends D110.
- **Decided by:** the maintainer ("Add an ecdsa-p384 id", plan D50).
- **Why:** no existing id named the curve Base's enclave path checks.

### D139 — Base Azul updates three pages together (2026-12-14)

- **Decision:** Base's move to its own proof system (Azul) updates the Base bridge row, the Rollup proofs `op-stack` row and the Base chain row in one change, from base/contracts at a pinned commit and Base's docs.
- **Decided by:** the maintainer ("Yes, in P1b", plan D49).
- **Why:** the Azul upgrade changes what all three rows describe.

### D140 — Lineth's "lattice-based" claim gets a caveat (2026-12-14)

- **Decision:** the Rollup proofs `linea` row quotes Lineth's README ("built on lattice-based cryptography") and says it does not reach Ethereum, where the proof checked is PLONK over BN254. Its level, schemes and `today` do not change.
- **Decided by:** the maintainer ("Add a caveat", plan D55).
- **Why:** without the caveat, Linea's own words suggest a post-quantum proof on Ethereum.

### D141 — Bridge gaps and the admin-keys examples (2026-12-14)

- **Decision:** the bridges page gains gaps on threshold signing (no standard threshold ML-DSA or SLH-DSA yet), per-chain verifier upgrades, rate limits as a brake rather than a cap, ZK light clients, and upgrade paths that still use ECDSA keys where the verifier checks no signature.
- The cross-category admin-keys gap gains cited bridge examples (Base, NEAR, WBTC, Hyperliquid, the Agglayer, CCTP, Across). The wrapped-asset inventory is out of scope.
- **Decided by:** the maintainer ("Bridge cross-cutting gaps", plan D9); their placement is an assistant default (plan D32).
- **Why:** the Bridges review listed them as cross-cutting risks.

### D153 — Milestones start with their date (2026-12-14)
- **Decision:** a milestone with a date starts with it, in the text's own words: a time phrase already in the text moves to the front; otherwise the date is written as "2027", "Apr 2027" or "12 Dec 2026", never more precise than the text.
- A reorder adds no fact and does not change `as_of`.
- **Decided by:** assistant default accepted by the maintainer (plan #69 D9, D44).
- **Why:** readers look for the date first.

### D154 — Hardware wallets: coin keys first, eight new devices (2026-12-14)
- **Decision:** the hardware page's first column is now coin keys (what protects the funds), then integrity and channel; `today` lists what the coin keys sign with, and integrity-only post-quantum code is cited in the integrity column.
- New rows: Passport, SeedSigner, OneKey, Bitkey, GridPlus Lattice1, NGRAVE, SafePal and ELLIPAL. A device with no post-quantum statement still gets its row, each layer "none (searched <date>)".
- **Decided by:** the maintainer ("Column first + intro line", and the device groups picked; plan #69 D14, D16); the "searched" rule and the `today` rule are assistant defaults the maintainer accepted (D35, D38).
- **Why:** the coin-key column is the one that tells whether funds are protected.

### D155 — Staking: ten new protocols (2026-12-14)
- **Decision:** the staking page gains SSV, Obol, Rocket Pool, ether.fi, cbETH, wBETH, Jito, Marinade, Symbiotic and Lombard, each layer cited or "none (searched <date>)", with the page's existing layer meanings.
- Lombard stays in Staking and never names Babylon; Obol's staked layer is research; Babylon shows both the API figure and the media figures of its fall.
- **Decided by:** the maintainer (all four groups, the triage picks and "Both readings"; plan #69 D19); the layer rules are assistant defaults the maintainer accepted (D35, D36).
- **Why:** the staking review listed these as the main omissions.

### D156 — A Wrapped assets page (2026-12-14)
- **Decision:** a new category, Wrapped assets (reference prefix `WA`, one layer): the keys that hold the reserves and that mint and redeem the token.
- **Status:** the single layer is superseded by [D298](#d298--the-wrapped-assets-table-asks-about-both-key-sets-2026-12-22), which splits it into reserve keys and token keys. The clause on the FBTC issuer site stands unchanged and is enforced by a test over all of `data/`.
- WBTC and cbBTC move there from Cross-chain bridges with their references; BTCB, kBTC and FBTC are added.
- The issuer site of FBTC is never linked or fetched; its row cites its verified contract source on Sourcify. Why: private reason, not recorded here.
- **Decided by:** the maintainer (plan #69 D56).
- **Why:** a wrapped token's risk is its custodian's keys, not a bridge's verification.

### D157 — Chain rows: Dash, Robinhood Chain and Aster; Dogecoin at research (2026-12-14)
- **Decision:** new rows Dash (accounts planned for Platform identity keys only), Robinhood Chain (no plan, linked to Arbitrum) and Aster (accounts planned, cited to its own X post).
- Dogecoin's accounts move to research (a draft proposal); Cronos consensus moves to planned; Polkadot gets a dated target; NEAR, Sui and Bittensor get cell and reference fixes with no level change.
- **Decided by:** the maintainer ("Add Dash", "Add Robinhood Chain", the Aster post given, "Research", "Apply all as proposed"; plan #69 D55).
- **Why:** the chain checks found published plans or drafts for these chains.

### D158 — Q-Proof and the Bitcoin consensus wording (2026-12-14)
- **Decision:** Software wallets gains a research row for David Chaum's Q-Proof, a wallet overlay that timestamps a commitment to a hash-based shadow key; the Bitcoin row links it.
- The row says that a spend without the shadow signature still confirms, that its standing is a convention among those who check, and that checking a receipt reveals the coin's public key.
- Bitcoin's consensus cell now says that Nakamoto consensus (proof of work, the most-work chain) uses no signatures, only SHA-256; its level stays n/a.
- **Decided by:** the maintainer ("this wallet seems highly experimental"; the consensus wording asked in conversation; plan #69 D57, D58).
- **Why:** Q-Proof is the first published tool for Bitcoin holders; "proof of work" alone hid the fork-choice rule.

### D167 — Upgrade paths on chain rows (2026-12-15)

- **Decision:** a chain row shows an upgrade path when its own project (core team, foundation or improvement-proposal process) published two or more ordered steps. Each step has a level, a date or "No date", and references; "Keys that never move" says which old keys stay exposed.
- Eight chains have one: Flare, Ethereum, Bitcoin, Solana, Sui, Algorand, NEAR and Canton. Bitcoin's steps are separate draft proposals with no agreed order, and the path says so.
- **Decided by:** the maintainer (plan #71).
- **Why:** a single milestone cell could not show an ordered plan or what each step leaves exposed.
- **Credit, added 2026-12-17:** the idea of showing an upgrade path comes from CertiK's post-quantum migration tracker (https://www.certik.com/post-quantum/migration). The steps here are built from each project's own sources and are never copied from it. The credit is also on the About page under "Ideas from others", beside the two other borrowed ideas.

### D168 — Rows and fields left out in plan #71 (2026-12-15)

- **Decision:**
  - No Bithumb row: its own notice pages could not be read. No Korbit row: only media reports were found.
  - NGRAVE, SafePal and ELLIPAL keep an empty "today" field, shown as "not stated": their only sources are the vendors' home pages, which do not name the schemes in use.
  - CH-0116 stays a release-notes page; the commit-pinning rule (D120) applies to code files only.
  - Dash and Aster are ranked from the same market listing as the other chains; Aster because its own docs call ASTER its native token.
  - Coinbase's exchange row does not cite Coinbase's July post: its key system's plan stays on the custody row, and the exchange row links it (D45).
- **Decided by:** the maintainer for Coinbase ("Point to the custody row"); the rest are assistant defaults under the plan.
- **Why:** each row needs its own primary source, and a fact is stated in one row only.

### D178 — Four timeline topics, and busy months split by topic (2026-12-15)

- **Decision:** every timeline event carries one of four topics, shown as a word after its date: Research & standards, Governments & agencies, Blockchains, Companies & products.
  - The rule is what is published, not who publishes it: a paper, a hardware result, or a standard or guideline from a standards body is research, whoever publishes it. A policy, mandate or advisory is government.
  - A month with more than 15 events is split under one heading per topic, with a jump line; old anchors stay.
  - The build refuses an event without a topic.
- **Why:** December 2026 held 51 of 179 events under one heading, and the maintainer asked for it to read better.
- **Alternatives considered:** split by week; a topic filter with no split; three topics; the site's categories as topics.
- **Decided by:** the maintainer (the four topics and the rule); the threshold of 15 was an assistant default the maintainer accepted. Plan #72 D15, D16.

### D185 — Silence Laboratories' chain support at planned after its Canton demonstration (2026-12-15)

- **Decision:** Silence Laboratories' chain support goes from research to planned.
  - On 15 Dec 2026 it showed 2-of-3 threshold ML-DSA-65 signing on a Canton test network, and it commits to SLH-DSA signing on Canton in January 2027. A dated commitment with a proof of concept is planned.
  - It is not testing: the release names no customer and publishes no transaction (D170).
  - Its row now cites the Pebble paper. The ML-DSA page names the two published threshold schemes, Mithril and Pebble, and says their signing is a multi-party protocol, not the signing FIPS 204 specifies.
  - Left out:
    - Falcon and "FXMSS" signing, which the vendor claims with no paper, code or demo;
    - the vendor's claim that BitGo's May simulation used Pebble, which BitGo's own release does not make;
    - the expert's untested view that a threshold signature can be told apart from a single-signer one.
- **Why:** the site's level rules, and the maintainer's rulings on the four open points.
- **Decided by:** the maintainer, from the assistant's proposals after a cryptography review.

### D190 — Exposure a project inherits from a component it does not control is named as such (2026-12-17)

- **Decision:** where a row's cryptographic exposure comes from another project's component — a prover, a settlement layer, a signature scheme it builds on — the row names that dependency, so a reader can see that the row may change without the project publishing anything.
- **Why:** three cases arrived together in plan #73. A rollup's only curve exposure lies in a prover it does not maintain, and that prover has published a migration; a payment layer and a client-side-validation protocol both rest on Bitcoin's signatures. Rows of this kind can go stale by inheritance, which the site had no way to show.
- **Alternatives considered:** a dedicated column, deferred until more rows need it; and treating inherited exposure as the depended-on project's row only, rejected because a reader looking up the dependent project would see nothing.
- **Decided by:** an assistant default applied in plan #73; awaiting the maintainer's confirmation.

### D194 — A row names the schemes in use once its code is cited, not before (2026-12-17)

- **Decision:** when a row's text says which classical schemes are in use, those schemes go in `today`, together with a detail citing the code that uses them. An empty `today` renders as "not stated", which is a claim about the sources rather than a blank.
  - Applied to Bridges' Starknet row: `today` now names secp256k1 and P-256 (secp256r1), beside a new detail citing the blockifier's syscall table, pinned with line numbers, which dispatches both curves' syscalls.
  - Where the sources genuinely do not state it, the row carries a dated search note instead.
- **Why:** the cell told the reader the question had not been answered while the row's own paragraph answered it two lines above, citing StarkWare's roadmap that the secp256k1 and secp256r1 syscalls behind L1-to-L2 messaging and the Ethereum bridge are quantum-vulnerable and stay until Ethereum migrates.
- **How the cell came to be empty, which matters:** the 14 Dec pass that gave the Bridges rows their `today` values and their cited code details filled twelve rows and emptied this one. The row's existing code reference covered StarkGate's proxy roles, not the curves, so no detail named a scheme beside pinned code and the project's own rule refused the value. Emptying it was the correct move at the time, not an oversight: the rule exists so that a statement about what secures something today points at the code that does it. What changed is the evidence, not the standard.
- **Alternatives considered:** a dated search note, rejected because nothing was searched for in vain; adding the row to the rule's exception list, rejected because that admits a claim by weakening a test instead of evidencing it; and leaving the cell empty, rejected for the contradiction with the row's own text.
- **Decided by:** found by the seat writing the refreshed-page tests (plan #73, T20), which held its test skipped rather than assert the wrong state, and traced to the commit that emptied it by the same seat; an assistant default, awaiting the maintainer's confirmation.

### D226 — A channel that was checked and found not to exist says so (2026-12-18)

- **Decision:** a row whose X account was looked for on the project's own properties, and not found, records `channels.x_none` with the date it was looked for. A row that carries no handle and no `x_none` has simply not been checked.
  - [D111](#d111--a-row-with-no-checked-channel-leaves-the-field-out-2026-12-13) stands: a handle still goes in only when it was checked, and a guess never does. This entry fills the gap D111 leaves, which is that leaving the field out makes "checked, the project has none" look exactly like "nobody has looked".
  - **The mechanism is a validated key, not a note.** `x_none` must be a `YYYY-MM-DD` date and may never sit beside `x`, so the two statements cannot contradict each other. Nothing renders it: the reader it serves is the next person to maintain the row, who would otherwise redo the research.
- **Why:** several rows have no X account because no organisation exists that could hold one. Bitcoin, Bitcoin Cash, Litecoin, Ethereum Classic and the Lightning BOLTs have no company behind them, so the absence is the correct answer rather than a missing field. Without a record, each of them invites the same fruitless search again.
- **The ten rows marked, all read on 2026-12-18:** `chains::bitcoin`, `chains::bitcoin-cash`, `chains::litecoin`, `chains::ethereum-classic`, `chains::kaspa`, `chains::lightning`, `bitcoin-layers::lightning`, `rollup-proofs::risc-zero`, `hsm-kms::crypto4a`, `software-kms::openbao`. Eight of the nine sites carry no X link at all; `kaspa.org` links an X **search**, not an account, which is why it counts as none.
- **Alternatives considered:** a `null` or empty value in `channels`, refused because the validator requires a non-empty object and a null says nothing about when; a free-text note in the row, refused because nothing would keep it in step or stop it rotting; and rendering the fact on the page, refused because a reader gains nothing from being told an account does not exist.
- **Decided by:** the maintainer approved recording the rule; the key, its validation and the refusal to render it are an assistant default.


### D234 — Twelve priority chains added, and the four claims that had to be checked first (2026-12-18)

- **Decision:** Blockchains gains twelve rows, taking it from 78 to 90: Nervos (CKB), Pearl, SKALE, QANplatform, Gnosis Chain, Fraxtal, zkLighter, Pharos, Celo, Berachain, Pi Network and Alephium. Every one is built from the project's own repositories, specifications, documentation, forum or posts, under [D63](#d63--rows-from-the-projects-own-sources-not-aggregators-2026-12-12).
- **Why these twelve:** eleven were the priority list of an internal survey of chains with no row. **X Layer, the twelfth on that list, is still missing**: an automated cross-reference reported it as present, and it is not in the data. It is a recorded follow-up, not part of this change.
- **Alephium is the twelfth row and came from the other direction.** It is in neither the survey nor the data, so nobody had assessed it. Its FAQ answers the question outright — quantum computers are "not an immediate concern", to be addressed "when it becomes a more significant threat" — which names no scheme and no date, so the row is None. That is a **stated position rather than a searched negative**, and the row says so; the key-type registry the protocol enforces holds four classical types and no post-quantum one.
- **Four claims in that survey came from other trackers and were checked against the projects themselves.** Each is recorded because the outcome differed from the claim:
  - **Nervos, "SPHINCS+ lock script deployed on mainnet": confirmed, and with a caveat the survey missed.** The deployment is real and checkable. But the deployed code cell is replaceable or freezable by a classical 3-of-5 secp256k1 multisig, so the post-quantum protection sits behind a classical gate. That belongs in the cell, not in a footnote, and it is there.
  - **Pearl, "P2MR spends with XMSS working on mainnet, no wallet support": partly confirmed.** The node does implement BIP-360 outputs and an XMSS opcode, and release binaries carry it. No mainnet spend through that path was found, so the row is Live, not Partly live. "No wallet support" is too strong: the wallet can spend such an output from a witness built elsewhere, but generates no XMSS keys.
  - **SKALE, "ML-DSA precompiles in review, Q1 2027 target": half right.** The precompiles were merged on 16 December 2026, which is past review. **No SKALE source for any date was found**, so the row carries no milestone and the Q1 2027 figure is not repeated.
  - **Pharos, "SLH-DSA planned, internal proof of concept": not found at all.** The word quantum does not appear anywhere in Pharos's documentation or in its operations repository. The row is None and says what was read.
- **Celo is the fifth correction.** The survey called it a "community thread only". The thread is real, but Celo's own X account also made a dated claim, and a third party has a working prototype on Celo Sepolia; the row separates the three and rests its level on none of the latter two. Level reasoning is in [D235](#d235--level-calls-on-the-twelve-chains-added-on-18-december-2026-2026-12-18).
- **The five signers of the Nervos multisig are not named.** The upstream file lists them with contact details; they are private individuals and this repository is public, so the row records that the gate exists and who controls it in the abstract, never who they are.
- **No row carries an X handle.** Only two of the twelve projects are in the verified account graph the channel test checks against, and neither has a handle recorded there. Under [D111](#d111--a-row-with-no-checked-channel-leaves-the-field-out-2026-12-13) the field is left out rather than guessed, and `x_none` ([D226](#d226--a-channel-that-was-checked-and-found-not-to-exist-says-so-2026-12-18)) would be false, since these projects do have accounts.
- **Five tests carry the new scope**, all of them figures or name lists, under [D26](#d26--test-edits-counts-and-fixtures-need-no-question-2026-12-11): the chain count in `tests/test_data.py` and `tests/test_coverage_data.py` (78 to 90), the ready-checklist row list and the post-quantum-production filter's members, and `DEFERRED_PROJECTS` in `tests/test_chain_rechecks_73.py`, which now holds X Layer alone. **No assertion was weakened**: the deferred list still stops a re-check from growing a row, for the one project that still has none.
- **Alternatives considered:** fewer rows researched more deeply, which is how the work was scoped in case it did not fit; and repeating the surveyed claims with the trackers attributed as a detail, refused because D63 allows that only beside a primary source, and for Pharos there is none.
- **Decided by:** the maintainer asked for the eleven and added Alephium. Which level each row takes, and the decision to publish "nothing found" for Pharos rather than the surveyed claim, are assistant judgements made on the sources read.

### D258 — Bitcoin's exposed public keys are a page with its own data file, not a category, and no row names an owner (2026-12-19)

**Decision.** The site gains `bitcoin-exposure.html`, "Bitcoin: exposed public keys": which of the 100 largest Bitcoin addresses already have their public key on the chain, and so which coins a quantum computer able to break secp256k1 would reach first.

It is a page and not a category. It has its own data file `data/bitcoin-exposure.json`, its own renderer, its own reference file with the prefix `BX-`, and one link in the Networks column, fourth, after Node upgrades.

**Why a page and not a category.** The nine levels of the legend say how far a project has carried its migration. An address has no migration state, so no level could be assigned to a row here, and no home-page count could be made from one. The plan decision pq-plan73#D48 already allows a page beside the categories for exactly this, and Node upgrades is the precedent.

**The exposure rules are on the page, above the results.** A reader who does not know that P2PK and Taproot publish the key from the moment they are funded, while the other four publish it on the first spend, cannot read the numbers at all. The rules table therefore comes before the figures, and a test asserts that order.

**No row names an owner.** The page publishes addresses, balances and spend counts and attributes none of them; an explorer's label is a guess, not a verification. This is enforced in the loader rather than left to a reviewer: a row of `addresses` or `proofs` carrying `owner`, `entity`, `label`, `name`, `exchange`, `wallet`, `attribution` or `holder` is a build error, and a test spoils a row with each of those eight words in turn to prove the check runs.

**The rich list is a starting point and nothing else.** A third-party aggregator chose which 100 addresses to check; every balance and spend count was read again from the chain. The table is therefore ordered by the balance this project read, not by the aggregator's rank, and no rank column is published — ordering by someone else's rank would give the aggregator authority over something it is not the source of ([D63](#d63--rows-from-the-projects-own-sources-not-aggregators-2026-12-12)).

**Three published counts are shown side by side, and none is named "the" number.** They measure different things, and the page says so: DefiLlama counts the whole chain (28.5% of supply, 17 December 2026), Chainalysis published an amount that moved ($30 billion, 11 December 2026), and this page is a floor from 100 addresses (7.7% of supply, 1,550,544 BTC, 18 December 2026).

- **The 35.9%-to-33% figure attributed to Chainalysis is not published here.** It sits in an article linked from the Chainalysis post, which could not be read; the post itself states only the dollar amount. The page says that, rather than repeating a figure whose source was not seen.
- **A falling share is not a falling risk**, and the page says so twice. The share drops only because coins move to addresses that have never spent; a key that has been published stays published.

**The P2PK figure is given as a range in millions, with where its uncertainty lives.** 1.6 to 1.9 million BTC, extrapolated from 500 sampled blocks. Most of that mass lies between blocks 10,000 and 50,000, where only 80 blocks were read and the unspent share falls from 90% to 12.5%, so the page says the middle of the band is not more likely than its edges.

**The figures check each other at build time.** `exposed_addresses`, `exposed_still_holding`, `exposed_btc`, the `checked_btc` total and every line of the by-type split are recomputed from the address rows. A total edited without its rows, or a row dropped without its total, fails the build instead of shipping a page whose own two numbers disagree.

**The page's `<lastmod>` is the day the chain was read**, from `as_of` in the data, as [D115](#d115--a-sitemap-for-search-engines-written-by-the-build-2026-12-13) requires; it is never the build day.

**Four of the 49 exposed addresses held nothing** when the chain was read, having spent everything. They stay listed, with that said in words beside the table, because their keys are public whatever the balance is.

**Alternatives considered:**

- a category under `data/categories/`, refused because every row would need a level the data cannot support;
- publishing the rich list's rank as a column, refused above;
- the full 100 rows rather than the 49 exposed ones, refused because the 51 that have never spent are the page's negative space and are given as a count, not as 51 rows that say "nothing to see";
- naming the owners that explorers label, refused outright: a wrong attribution of 157,010 BTC is a serious harm and the chain supports no attribution at all;
- re-reading the chain on 19 December for the page, refused because the dataset is coherent as one snapshot; a spot-check of five addresses that day found four unchanged and the one Taproot address moved, which is why the caveat about balances moving block by block is on the page.

**Decided by:** the maintainer asked for the page. That it is a page rather than a category was the run orchestrator's reading, checked against `pqsite/` before building. The owner-name check in the loader, the ordering by read balance, the withdrawal of the unverified Chainalysis figure and the wording of the P2PK uncertainty are assistant judgements made on the sources read.

### D280 — Old keys are labelled with ten unranked answers, not a graded level (2026-12-21)

**Decision:** each row with a published migration carries a `legacy_keys` line
answering "do legacy keys still unlock funds after migration?" with one of ten
labels: No classical key, Revoked, Replaced, Valid until removed, Separate
account, Classical key still signs, Retirement announced, Sunset by rule, Both
keys sign, Not stated. The labels are **unranked**, and the field is a line in
the row's details rather than a ninth column.

**Why unranked.** The site's eight columns measure progress toward
post-quantum; this measures residual exposure *after* migrating, a different
axis. A rank would make Aptos' reversible rotation look worse than Bittensor's
irreversible revocation, when reversibility is a feature only the post-quantum
key holder can use.

**Why a line and not a column.** Sixty-three rows have no migration and so no
answer. Sixty-three identical cells on a table already carrying eight columns
would measure an axis ruled not comparable to them. Had it become a column, the
empty rows would have read "No migration yet", never "not applicable": those are
the rows whose old keys are entirely exposed, and "not applicable" reads as
reassurance.

**The idea is PQ Tracker's**, carried there as "Old keys" among eight metrics.
The question was taken; the answers were not. Every row was built from the
project's own documentation, code or proposals, and a credit line ships in the
"Ideas from others" section.

**Two labels were added by the second pass, against the first pass's own
findings.** The survey of the 27 most advanced rows reported that no chain
publishes a deadline and that none requires both signatures. Both were true of
those 27 and false of the four rows below them: BIP-361 specifies a flag-day
five years after activation, and Flare's hybrid stage has every transaction
signed by both the ECDSA and the post-quantum key.

**Boundaries that were argued rather than assumed.** *Sunset by rule* against
*Revoked* is not about who decides but about what happens to a reader who does
nothing. Under *Revoked*, inaction keeps the old key working and keeps its
exposure: Bittensor's binding and Ethereum's EIP-7851 fire only when the holder
fires them. Under *Sunset by rule*, inaction ends with the key not working and
the coins possibly unrecoverable.

**That makes Bitcoin the one row where doing nothing can cost the funds even if
no attacker ever appears.** Every other label's worst case for inaction is the
same — still exposed to a quantum attacker.

**Scope of that sentence, clarified 2026-12-21.** It is a claim about the ten
old-keys labels, not about the whole site. Within the 31 rows that carry
`legacy_keys`, Bitcoin is alone: Zcash's label is *Separate account*, for the
post-quantum transparent addresses NU8 adds. But [item 13 of the gaps
list](../data/gaps.json) records a second place where inaction can cost funds
with no attacker: Zcash expects funds left in the Sprout, Sapling and Orchard
pools to become permanently unspendable once those protocols are switched off.
Celestia is a weaker case, planning to be able to freeze ECDSA accounts with
recovery by a zero-knowledge proof of the seed phrase deferred, so its funds are
frozen rather than lost.

**Why the clarification was needed.** Read as a claim about the site, the
sentence is false, and a draft written from it tonight said "the only published
case" before a check against our own data caught it. The old-keys labels describe
what a migration does to an account's own key; a pool being switched off is a
different mechanism and sits in the gaps list, which is why one does not appear
among the other's labels. Anything written for readers should say "on two
chains", naming both mechanisms. This one is the difference between
"migrate eventually" and "migrate before the flag-day", which is what a reader
acts on.

*Sunset by rule* against *Retirement announced*: Arc, Stellar and the XRP Ledger
state an intention, BIP-361 specifies a consensus mechanism on a schedule. If
the vocabulary is ever cut back, Bitcoin merges there and **not** into *Revoked*,
which would imply twice over that the holder chose it and that the old key dies
only for those who act. *Both keys sign* against *Classical key still signs*: on
TON and QANplatform the post-quantum key authorises nothing, on Flare it is in
every signature and neither key can be removed.

**A "Not stated" here cites its source**, unlike the upgrade-path field before
D276 amended it. A source read and found silent is evidence.

**Alternatives considered:** a graded level, rejected above; a ninth grid
column, rejected above; merging *Valid until removed* with *Separate account*,
offered by the survey and advised against by it; and folding Flare into *Not
stated*, which would hide the only "both signatures" case on the site.

**Decided by:** the maintainer, in interview, on the surveying seat's
recommendation. The ten labels and their boundaries are that seat's work.

**Status: partly superseded on 2026-12-28 by [D452](#d452--old-keys-gains-an-eleventh-label-no-migration-yet-2026-12-28).** The field now goes on every chain row except the n/a row, with an eleventh label, "No migration yet"; the ten labels and their boundaries stand.

**Note (2026-12-30), on Bittensor.** The design holds: the holder still cannot undo a binding, and "Revoked" stays. But a flaw in the proof-based migration route let someone other than the holder fire one on 30 December 2026, and runtime 607 undid six such bindings by a runtime upgrade (subtensor pull request 3606). So "fire only when the holder fires them" above describes the design, not every binding made; see [D467](#d467--a-security-firms-incident-report-may-be-cited-on-the-affected-row-named-and-attributed-bittensors-proof-based-migration-incident-is-recorded-2026-12-30).

### D281 — Every row with a published path answers the old-keys question (2026-12-21)

**Decision:** a chain row carrying a `path` carries a `legacy_keys` line, and a
test asserts it. A row that answers "Not stated" satisfies this; a row that is
silent does not.

**Why:** the first survey scoped itself to accounts at `testing` or above and
found four rows below that line with published migrations and no answer — one
of them Bitcoin, whose answer turned out to be the most consequential in the
set. A scope rule that was reasonable when written left the most exposed rows
unexamined, and nothing would have reported that.

**What it does not require.** A row with no published path needs no line; those
rows have no migration to ask about. The invariant follows the path, not the
level.

**Decided by:** a seat's finding after its own survey's scope proved too narrow,
accepted as a default.


### D310 — Who can upgrade a smart account is prose in its row, not a column or a layer (2026-12-22)

**Decision:** on Smart-contract wallets, the upgrade or admin key of each account is written in that
row's `details`, with one gaps bullet for the pattern. It is not a new column, and not a second status
layer.

**Why:** a post-quantum signer behind a classical upgrade key is only partly post-quantum, and the page
can show it from primary sources on several rows today. But every level in the legend means
*post-quantum readiness*, and "who can upgrade this" is a different axis: as a layer it would enter the
level summary and the overview bars, where "Rows per level — Upgrade key" reads as nonsense. Prose costs
no new vocabulary and sits beside the signature facts the reader is already reading.

**Alternatives considered:** a second status layer, which the renderer does allow (`bitcoin-layers`
declares two) and which would cost about six cells and one label line, rejected for the reason above; an
extra column, which is blocked by code — `EXTRA_COLUMN_HEADINGS` holds exactly `country` and
`customer-action`, asserted against `EXTRA_COLUMNS` in `pqsite/render/category.py`.

**Decided by:** an assistant's recommendation in an assessment of the page review, applied by a seat. The
review had asked for a column.


### D316 — Vector at Testing and Squads at Planned, and Smart-contract wallets is their home (2026-12-22)

**Decision:** Blueshift's Vector and Squads's multisig become rows on Smart-contract wallets, at
**Testing** and **Planned**. The two detail cells that carried them on the Solana row of Blockchains are
replaced by one pointer to those rows, which still cites the same sources.

**Why the levels.** The maintainer approved both rows on the condition that each project's own
documentation be read first; reading it set the levels.

- **Vector cannot be Live.** Its own README warns that "Vector 2.0 is not deployed and no audit of it is
  complete", and marks five of its seven verifiers unaudited, Falcon-512, XMSS and MAYO-2 among them.
  The programs are nonetheless deployed and executable on Solana mainnet, read by RPC on 22 December, so
  Planned is too low. Testing is the fit: released software whose own documentation describes a version
  that is not the one deployed.
- **Squads cannot rest on mainnet evidence.** It says it has "a working implementation of Falcon-512
  (FN-DSA-512) signing on Solana mainnet" and cites no program, transaction or release, and the Solana
  Foundation's timeline repeats the claim without citing one either. A closed product needs a named
  client or a checkable key, account or transaction, and there is none. What is checkable is the
  roadmap, "a broader production rollout in early Q1 2027", which is Planned exactly.

**Why here and not on Blockchains.** Both are products built on Solana, not parts of the chain's own
plan, and both were already detail cells on the Solana row — a second home for the same facts is how two
pages drift apart. The row is the canonical home and the chain row points at it.

**Alternatives considered:** the review's own proposal, Vector at Live and Squads at Testing on the
strength of three media reports of a "first 2-of-3 approval on mainnet" with no transaction hash,
rejected because the projects' own documents say less than the media and the chain foundation do;
leaving both as detail cells on Solana, rejected because a product with its own audit status, upgrade
authority and roadmap is a row.

**Decided by:** a seat, from each project's own documentation and an on-chain read, on the maintainer's
standing approval of the two rows.


### D318 — The Arc post-quantum account has one row, on Custody, and other pages link to it (2026-12-22)

**Decision:** the SLH-DSA smart account used in the Taurus and Swissquote pilot on Arc stays a single row
on Custody. Smart-contract wallets carries a one-sentence `see_also` pointing at it and no row of its own,
and the same holds for any other page the pilot touches.

**Why:** the review asked for it as a row here on the grounds that the site shows it only on the home
page. That premise is wrong — it is already a full row on Custody, with three references, plus a timeline
entry and the Arc chain row — and the reason to leave it there is stronger than the reason to move it. The
account is a custody product executed for one named bank, not a wallet a reader can obtain, so it does not
meet the usability test this site applies to a Live or Testing wallet. Two pages carrying one pilot as
independent rows is how they drift apart.

**What is not lost.** The upgrade-key observation the review wanted surfaced is already written in the
custody row's own reference: a single administrator address without contract code can replace the
account's code at any time, without delay. The `see_also` sentence says that much and sends the reader to
the row that holds the evidence.

**Alternatives considered:** a row here as well, rejected as above; no mention at all, rejected because a
reader of this page looking for post-quantum smart accounts on mainnet should be told one exists and
where.

**Decided by:** an assistant default in an assessment of the page review, applied by a seat. The
stablecoins seat was told the same, since the pilot reaches that page too.


### D319 — On Stablecoin issuers the Arc pilot is a page-level pointer, not a Circle detail (2026-12-22)

**Decision:** Stablecoin issuers carries the Taurus and Swissquote pilot as a one-sentence page-level
`see_also` to the Custody row, under [D318](#d318--the-arc-post-quantum-account-has-one-row-on-custody-and-other-pages-link-to-it-2026-12-22).
The detail that had been added to the Circle row is removed. The sentence keeps the two things this page
needs: that someone other than Circle has used Arc's verifier on mainnet, and that the pilot authorised an
account's own operations rather than USDC token logic.

**Why:** the detail restated the Custody row's `chain-support` cell almost item for item — the same two
dates, the same ERC-4337 account, the same parameter set, the same verifier, the same two references — and
that is what [D45](#d45--coinbase-in-both-categories-2026-12-11) forbids and how two pages drift apart.
The custody cell is also the better place for it: it is graded against a custodian's keys, which is what
the pilot is evidence about.

**Status:** this supersedes the instruction in the page review's assessment, which called for a detail with
refs and rejected a `see_also` on the ground that Taurus is not Circle. That objection holds for a *row*
`see_also`, which names the same organisation on another page; it does not hold for the category's own
`see_also`, which exists precisely to point at a row another page owns. Circle's row keeps its row-level
`see_also` to the CCTP row on Cross-chain bridges, which is the same-organisation case.

**Alternatives considered:** keeping a shortened detail, rejected because any wording long enough to tell
the reader what the pilot was restates the custody cell; saying nothing, rejected for D318's reason, that a
reader of this page should be told post-quantum authorisation exists on Arc mainnet and where the evidence
is. The upgrade-authority limit is not restated either: it is in the custody row's own reference, and the
sentence says that much.

**Decided by:** the smart-wallets seat raised D318 and told this seat; applied here by the stablecoins seat
after reading the custody row's cell text, which the first pass had not read.

### D313 — Stablecoin issuers shows "Signatures today" from one sourced row (2026-12-22)

**Decision:** the Circle row's `today` is `["ecdsa-secp256k1"]`, which makes the "Signatures today"
column appear on the page. The other six rows keep an empty `today`, which the renderer's own comment
reads as "the source does not say", not "this row uses no signature". Each is filled only when a source
read for that row supports it.

**Why:** the review asked for the column and the brief assumed a code change and a decision. Neither is
needed: the column is shown whenever any row of a category has a non-empty `today`. What was missing was
a sourced row, and USDC's contract supplies one. The key roles the review wanted in the same cell are
prose and go in `params`, since `today` is a validated list of algorithm ids.

**Alternatives considered:** filling all seven rows at once, which would have meant assuming that every
ERC-20 on the page is secp256k1 rather than reading each issuer's contract; leaving the column off until
more rows are sourced, which withholds a fact the page can already state. The heading needs no entry in
`TODAY_HEADINGS` ([D292](#d292--a-category-may-name-its-own-signatures-today-column-2026-12-22)): on this
page every value really is a signature scheme.

**Decided by:** a seat applying the page review's assessment, as an assistant default.

### D314 — The Paxos row names the four tokens its own text names (2026-12-22)

**Decision:** the row is "Paxos (USDP, PYUSD, PAXG, USDG issuer)". Its text and `params` already named
all four, citing Paxos's own blog, while the name listed two.

**Why:** a reader scanning the table could not tell that the row covers USDG, and the review proposed
adding it from a third-party issuer directory, which the page did not need. PAXG is tokenised gold rather
than a stablecoin, but the row's name says which tokens the row's statements cover, and the statement
Paxos published covers it with the others.

**Alternatives considered:** "Paxos (USDP, PYUSD, USDG)" as the review proposed, which leaves the name
disagreeing with the text about PAXG; moving PAXG out of the text, which would drop a token Paxos's own
plan names.

**Decided by:** a seat applying the page review's assessment, as an assistant default. Whether a gold
token belongs on a stablecoin page at all is left to the maintainer.

### D315 — A USDC permit that cannot expire is a gap; an EIP-3009 authorisation is guidance (2026-12-22)

**Decision:** the two halves of the review's permit finding are split by whether a holder can act. The
EIP-2612 permit, whose `deadline` may be the maximum uint256 and which has no cancel, goes in the gaps.
The EIP-3009 authorisation, which `cancelAuthorization` can withdraw, goes in the takeaways. The review's
advice to "revoke unlimited, non-expiring permits" is not written anywhere.

**Why:** USDC has no permit-cancel, so that advice sends a holder looking for a control that does not
exist. The exposure is also narrower than the review states: a permit is consumed once and its nonce is
sequential, so what is at risk is an unused permit, signed and never broadcast, which a later permit by
the same owner invalidates. EIP-3009 is the opposite case, keyed by a nonce the signer picks, and the
review conflates the two.

**Decided by:** a seat applying the page review's assessment, from the contract source (ST-0013). The
split is the assessment's; the review had both halves as one bullet and as reader advice.


### D356 — Six oracles join the page, five of them with no plan (2026-12-23)

**Decision:** the Oracles page gains DIA, UMA, Tellor, SEDA, Stork and Flare FTSO, taking it from five rows to eleven. Flare FTSO is `planned`; the other five are `none`, searched 2026-12-23.

**Why Flare FTSO is the only `planned` one:** Flare's post of 14 December 2026 names the schemes (ML-DSA and SLH-DSA precompiles), a date (Q2 2027) and the component (the FTSO, among the data protocols the Flare Systems Protocol supports), which is what the Planned criterion asks for.

**Why the other five are `none`:** no post-quantum statement was found from any of them, searched across each project's documentation, website, blog and GitHub organisation, and across each site's own sitemap — DIA's 5,281 pages, Tellor's 191, Stork's 43, SEDA's and UMA's. UMA's governance forum and improvement proposals were searched too.

**UMA's forum draft does not move its level.** A forum member posted a "bunker mode" voting proposal on 8 October 2026, calling it a rough first draft; it hides public keys behind fresh addresses rather than adding a post-quantum signature, names no scheme and no date, is not a UMA improvement proposal, and had no reply on 23 December 2026.

**What each `none` row adds beyond the level:** the signature scheme in use, cited to the project's own code, and how many keys authorise a price. A new gap says that three of the new rows rest on a single key — DIA's authorized signer on Cardano, SEDA Fast's one stored signer, and Stork's one signing address on Base — because a level says whether a plan exists and not how many keys an attacker would need.

**The first gap was rewritten.** It said three of five oracles have no plan; it now says eight of eleven, and names the scheme each one still rests on.

**Alternatives considered:** adding a signers-needed column, as the draft proposed, which would change what every row on the page shows and is left to the maintainer; splitting SEDA into two rows for SEDA Fast and SEDA Core, rejected because both are one project's services and one row can name both.

**Decided by:** the maintainer, who approved the six rows; the levels and the wording are a seat's, from each project's own sources.

### D358 — Flare FTSO gets a row of its own, because it grades different keys from Flare's chain row (2026-12-23)

**Decision:** Flare appears in two categories. The Blockchains row grades Flare's user account keys and its validators' consensus keys; the Oracles row grades the FTSO data providers' signing keys. Each row says which keys it grades, and the Oracles row links to the chain row.

**Why that is not a duplicate:** the three key sets are distinct and migrate on different paths. Flare's own plan treats them as three components, and only the data-provider component is what an integrator reading an oracle page needs.

**The chain row's milestone already named the FTSO**, because it describes the whole plan. That is a description of the plan, not a grade of the FTSO's signatures, which had no row until now.

**One thing the oracle row adds that the plan does not cover:** the fast feeds also check a provider-selection proof computed on BN254, the curve the Ethereum Foundation said on 6 December 2026 to treat as insecure even against classical attackers. The row states that breaking BN254 alone would not forge a price, because the provider's ECDSA signature is still required, and that what it could weaken is the fairness of the selection.

**BN254 is in the row's "signatures today".** The contract that checks the proof is registered and deployed on Flare mainnet, so this is a curve in use and not a demonstration — unlike Chainlink's BN254 verifier, which the Chainlink row leaves out of `today` because only its library's own demo contracts use it.

**Alternatives considered:** folding the FTSO into Flare's chain row as a third layer, rejected because a layer added to the Blockchains page applies to all ninety rows; leaving the FTSO out because Flare is already tracked, rejected because the keys it grades are graded nowhere else.

**Decided by:** a seat applying the oracles post-quantum review, as an assistant default, on the maintainer's approval of the six rows.

### D362 — Eleven chains join the Blockchains page, five of them because an absence check finally had somewhere to look (2026-12-23)

**Decision:** ArcBlock, IoTeX, THORChain, Conflux, HSK Chain, Decred, Arweave, Kite, MegaETH, Manta Pacific and Katana get rows, taking the page from ninety to a hundred and one.

**Six carry published work:** ArcBlock's accounts are live, IoTeX's, THORChain's and Conflux's accounts and consensus are planned, and HSK Chain's and Decred's are none because what each has published does not reach a level.

**Five were proposed as "no post-quantum work found" and were re-searched first**, under D331. Four of them survived that as absences and one did not: Arweave's founder had published a direction eleven days earlier, on a channel the research never opened (D365).

**Decred's one post-quantum change is real and is about something else.** It protects the privacy of coin mixing with a key-encapsulation mechanism, which signs nothing, so the accounts cell says what the change does rather than crediting it to signatures.

**HSK Chain stays at none rather than research** because its announcement names no algorithm, no date and no milestone, and cites no proof of concept, prototype, benchmark or paper. Under D56 there is no concrete element to carry a level, and under D61 there is nothing to call research.

**ArcBlock is live, not in production.** The chain carries ML-DSA-65 and SLH-DSA-SHA2-128s accounts and ArcBlock published the first transfer under each, but those transactions are ArcBlock's own. D81 asks for real use by users, and D76's Algorand contrast asks for a wallet: ArcBlock's own announcement names the wallet upgrade as the next milestone.

**Five rows grade a sequencer that an upstream roadmap covers**, and D338 governs all five: HSK Chain, Manta Pacific and Katana are OP Stack chains inside OP Labs' 2027 target, and each cell says the roadmap exists, what it covers, and that the chain has published nothing adopting it. Kite is the same shape against Avalanche's ACP-312. MegaETH runs its own stack, so no upstream roadmap covers its keys at all.

**THORChain now has two rows and they grade different keys.** The Bridges row grades the Asgard vault committee's threshold signatures; this row grades the chain's own accounts, validators and transport. The chain row links to the bridge row and says which keys each covers.

**What was deliberately left out:** a Decred row on the Privacy protocols page, because the mixing mechanism's scheme has no entry in `data/algorithms.json` and adding one is a maintainer's call; and a `ready` block on ArcBlock, which its accounts level allows, because the custody criterion would have to assert a search nobody made.

**Alternatives considered:** publishing all eleven as the research proposed, rejected because five rested on an absence check that had not read the projects' own channels; and holding the six cleared rows until the five were settled, rejected because the six do not depend on them.

**Decided by:** the maintainer, who asked for the eleven to be added in v0.3.0, with the levels and the omissions as an assistant default.

### D372 — HashKey's custody business is deliberately not graded, although its announcement is already cited (2026-12-24)

**Decision:** HashKey Group's announcement of 21 December 2026 supports one row, the HSK Chain row on the Blockchains page, and no row anywhere else. The group's custody business gets no row on the Custody page.

**Why:** most of what the announcement describes is custody work rather than chain work — testing protocols for address management, key rotation and secure asset migration, and an audit of the group's current cryptographic implementations. That is the material a Custody row would be built from, and nobody has researched its sourcing. Grading an entity on evidence that has not been checked is worse than leaving it out, because a published level says a search was made.

**What the chain row says, and why that is all it says:** a plan exists that names nothing. The announcement gives no algorithm, no date and no milestone, and cites no proof of concept, prototype, benchmark or paper, so under D56 there is no concrete element to carry a level and under D61 there is nothing to call research. The row stays `none` on both layers and the custody sentence appears as a detail, describing the announcement rather than grading the business.

**This is an absence of work, not a finding.** No conclusion about HashKey's custody should be read out of the omission, and the research is deliberately not opened now.

**Alternatives considered:** a Custody row at `none`, rejected because `none` is itself a graded claim that rests on a search; and dropping the custody sentence from the chain row, rejected because it is the most accurate description of what the announcement is about.

**Decided by:** the maintainer, on 2026-12-24, confirming a seat's recommendation.

### D371 — The Rank column filled to 66 rows, and what a blank rank means (2026-12-24)

**Decision:** fifteen Blockchains rows gain a market identifier, so the Rank column carries a figure on 66 of its 101 rows instead of 51. The rows are Arbitrum, Optimism / Superchain, Mantle, ZKsync Era, World Chain, Gnosis Chain, Unichain, Pi Network, Conflux, THORChain, Arweave, Decred, Nervos (CKB), Kite and zkLighter.

**[D118](#d118--coverage-from-the-second-review-24-chains-six-custodians-the-admin-keys-gap-2026-12-13) is reaffirmed, not superseded:** a chain carries an identifier only when its own asset is inside that day's top 200, which is the ranked listing the rank file is built from. The column therefore stops at 66 of 101 rows by design, and a half-empty column is not incomplete work.

**So a blank cell on the 35 remaining rows means one of two things,** and both are honest: the chain publishes no asset of its own, as Base, the Lightning Network and the Liquid Network do not, or it publishes one that sits below the top 200, as Celo, Berachain, Ronin, Linea, Scroll, MegaETH, Katana, Manta Pacific and HSK Chain do.

**Each identifier was matched to the asset the chain's own project publishes,** read from the project's documentation, never to an asset that merely shares a name or a ticker. Where a chain charges gas in another asset but publishes a protocol token of its own — World Chain with WLD, Gnosis Chain with GNO, ZKsync Era with ZK — the row takes that token, as Polygon PoS and Starknet already did.

**An identifier the rank file does not rank still stops the build, under [D5](#d5--market-cap-order-from-coinmarketcap-the-rank-only-2026-12-10).** That is what catches a mistyped or wrong identifier, so it is kept deliberately: the page is never published with a figure that belongs to another asset, and never with a blank that hides a mistake.

**The Stable row is blank pending confirmation.** Stable's own documentation names STABLE as the governance token of its mainnet, and the market lists a "Stable" at rank 99; a second and unrelated asset, the USDFI protocol's governance token, trades under the same ticker on the same host chain.

**It could not be settled from the listing alone.** The field that would disambiguate the two is the listing's own website field, which is reachable only by reading a page whose terms forbid automated reading, so the row carries no identifier until a source that may be read legitimately settles it.

**The rule, stated in general: a token published by the sponsoring protocol counts as the chain's asset for the Rank column.** It governs three rows — Unichain with UNI, World Chain with WLD and Gnosis Chain with GNO — and it does not require the token to be the chain's gas asset, or to be published by the chain rather than by the protocol that launched it.

**Unichain settled it.** Unichain and World Chain are both `L2 (OP Stack)` in `kind`, so one carrying its sponsor's token while the other stayed blank rested on no principle; Uniswap's own whitepaper puts UNI at the centre of Unichain's validation network, so the row takes it.

**Alternative considered for this rule:** removing WLD and GNO instead, which would have taken the column from 65 rows to 63. The maintainer chose consistency and the fuller column.

**Why:** the Rank column exists to show that market standing says nothing about how far a chain has moved its signatures, and a half-empty column cannot make that point. A wrong identifier would be worse than a blank, because the page would then state another asset's rank as this chain's with no warning.

**Alternatives considered:** letting an identifier with no rank render as a blank instead of failing the build, rejected because a wrong identifier would then be invisible rather than loud, which is the one failure this column cannot afford. Anyone meeting a half-empty column will have that idea, and this is the entry that answers it.

**Also considered and offered as separate work:** reading further down the ranking than the top 200, which needs the rank tooling to fetch more than one page; it was not taken, so the tooling is unchanged.

**Decided by:** the maintainer, on 2026-12-24, who reaffirmed the top-200 rule, kept the build error, ruled that a sponsoring protocol's token counts as the chain's asset, and held the Stable row blank until it can be confirmed. The per-row matches are an assistant default built to that.

### D376 — [alloc] init's Bitcoin work is deliberately not a row, and what would change that (2026-12-24)

**Decision:** the site carries no row for [alloc] init, for Bitcoin PIPEs, or for Shielded Bitcoin, and the omission is recorded rather than left silent.

**What it is:** [alloc] init is a cryptography research company whose own site says it "develops cryptographic protocols for Bitcoin" and that it is building Shielded Bitcoin, a non-custodial privacy metaprotocol on Bitcoin L1 resting on a primitive it calls Bitcoin PIPEs. It speaks for itself and not for Bitcoin, so nothing it publishes can move the Bitcoin row.

**What was published:** EPOQUE, a paper of 22 December 2026 on witness encryption from generalised affine determinant programs, announced in a thread on the company's own account. Its abstract calls the primitive "plausibly post-quantum secure" and outlines a post-quantum instantiation with a hash-based SNARK; the figure it reports is a ciphertext of about 0.80 TB for the benchmark statement it uses.

**The rule it rests on:** a row grades a project and its published plans, not a cryptographic primitive. There is no testnet, no release and no network to grade, and every one of the 18 `research` cells on the site belongs to an operating project or product rather than to a research house.

**Why not a Bitcoin layers row at `research`:** the six rows on that page are shipped or shipping protocols, so a paper-stage metaprotocol beside them would make the page's rows mean two different things.

**Revisit when there is a testnet.** That is the condition, and it is written here so that the next person who meets the paper finds this entry instead of re-making the decision.

**Decided by:** the maintainer, on 2026-12-24, on a seat's recommendation, choosing to record the omission rather than drop the source silently.

### D388 — `lattice-other`, so that a chain graded `production` can name the scheme it signs with (2026-12-25)

**Decision:** the closed list of algorithm ids gains `lattice-other`, "Other lattice-based signatures", in the `lattice` family, standard "various (no single standard)". Abelian then reads `schemes: ["lattice-other", "ml-kem", "fn-dsa", "slh-dsa"]` and `today: ["lattice-other"]`, and Zcash's `today` gains `hash-based-other`.

**What the published page said before this.** Abelian's PQ schemes cell rendered the muted word "none" and its Signatures today cell "not stated", beside the `■ In production` badge on accounts, and no legend note on that page explains either word. The table told readers that the chain this site grades highest for post-quantum accounts uses no post-quantum scheme.

**The rule both fields follow, stated because it was only ever implicit:** `schemes` holds the post-quantum schemes a row uses, tests or plans; `today` holds what the row signs with today, and a post-quantum scheme enters `today` as soon as it is live on mainnet, not only when it is the only option.

**Six rows already followed it** — Algorand (`fn-dsa`), Nervos (`slh-dsa`), Cellframe, Mochimo, QRL and Quantus — and Nervos's lock is opt-in, so "opt-in" was never the test. Zcash was the one row in production on a post-quantum scheme whose `today` did not name it, since NU8 activated on 17 December 2026.

**Why a new id was the only honest fill for Abelian.** Its production scheme is its own: a linkable ring signature for shielded coins and a plain lattice signature for pseudonym coins, from the PQRingCT and PQRingCTX libraries, whose parameters state no security level, name no paper and match no NIST parameter set. `hash-based-other` is the wrong family, and `ml-dsa` would have been false — the code reuses some of ML-DSA-87's constants but not its modulus, its matrix shape or its compression.

**The entry is the lattice counterpart of `hash-based-other`,** which already carries Zcash's Bonsai and Mochimo's WOTS+, and single-chain ids are not new on this list: `shrincs` serves Bitcoin alone, `lattice-fhe` Zama, `redjubjub` and `redpallas` Zcash.

**`ml-kem` carries Kyber768 round 3**, the mapping Cellframe's round-1 Dilithium already has to `ml-dsa` and Foundation Passport's "CRYSTALS-Kyber" to `ml-kem`; `params` names the actual variant, as those rows do.

**`fn-dsa` and `slh-dsa` are the Blanc Fork's**, planned and not shipped, as Canton's SLH-DSA fallback and QRL's ML-DSA-87 for QRL 2.0 already are. They needed a new details bullet, because the two tests that bind these fields to the row's prose read only its layer cells and details — never its milestone.

**The milestone says "2027, which Abelian marks TBC" and carries no `date`.** A date the publisher itself marks provisional must not render as a settled one, which is what a `date` field would have done.

**The same change corrects an absence the project's own page contradicts:** the custody criterion said a search on 15 December found no MEXC delisting notice, and Abelian's site has since announced the delisting with a withdrawal deadline of 22 January 2027. The criterion now cites that page, dates it, and says that MEXC's own notice was not read — the scope of what was actually seen.

**Alternatives considered:** `schemes: ["ml-kem"]` with no new id, rejected because the page would then present FIPS 203 as Abelian's post-quantum cryptography and omit the scheme its `production` badge rests on; and leaving both fields empty, rejected because the gap between the badge and the standard is the whole reason the chain pages carry a signature-schemes section.

**Cost accepted with it:** one line in `ALGORITHM_IDS`, a family-word line in `tests/test_scheme_text.py` and `tests/test_today_text.py` so the new id is matchable against prose that says "lattice-based", four new `AL-` references, and a `docs/` rebuild for the new `algorithms/lattice-other.html` and its sitemap line. The tests still require the scheme to be named and cited in the row's own text.

**Decided by:** the maintainer, on 2026-12-25, on a seat's recommendation, for the id, the Blanc Fork schemes and the MEXC correction. Zcash's `today` is an assistant default from the convention the six rows above already set.

### D428 — "Keys that never move" becomes a prose field, as every other prose field already is (2026-12-25)

**Decision:** an upgrade path's `old_keys.text` may be a string, as before, or a prose list: blocks of paragraphs and bulleted lists. `_check_path` accepts it through `is_prose`, the same gate the other prose fields use, and `_upgrade_path` renders it with `prose` instead of `text_with_refs`.

**Why:** the field renders as a single `<p>` and several cells carry parallel ideas, so they ran past [D60](#d60--short-paragraphs-everywhere-2026-12-11) with no way to divide them. D60's own sentence prescribes the remedy — "a paragraph that lists parallel items becomes a lead sentence plus bullets" — and the field had no shape to express it.

**`path` is the precedent sitting beside it.** The steps of the same block render as an `<ol>`, one `<li>` each, so no step has ever had to share a paragraph and the limit has never bound there. `old_keys` closes that block and was the one part of it with no structure.

**The label still opens the lead sentence.** `prose` gained a `prefix`, so "Keys that never move: " joins the first paragraph rather than standing alone above the bullets. A split row and a one-paragraph row therefore begin identically, which keeps the rendering of the rows that need no split byte-for-byte unchanged.

**The `EXCEPTIONS` table in `tests/test_paragraph_length.py` stays empty.** It was the other way out and it was refused: the cells were past the rule, not past a quirk of the test, so an exemption would have recorded the breach rather than removed it.

**Alternatives considered:** a new `items` list beside `text`, which would have invented a second shape for prose that the codebase already has one for; and the exceptions table, above.

**Decided by:** the team lead, who measured the other cells and ruled for structure over an exemption. The prose-field shape, rather than a bespoke one, is a seat's default.

### D429 — Six cells were past the rule, not the three that were past the ceiling (2026-12-25)

**Decision:** all six `old_keys` cells over 60 words are split into a lead sentence and bullets: Ethereum, Bitcoin, Solana, Arc, Sui and Canton. The longest block of prose is now 43 words. The four cells at or under 60 — NEAR, Algorand and Flare at "Not stated", and Meteor at 48 — keep their single string.

**Why the count differs from the ruling that ordered it.** The ruling named three cells, measured against the 80-word ceiling the test enforces: Ethereum 79, Bitcoin 79, Solana 78. But D60's rule is 60 words and the test allows slack to 80, so Arc at 72, Sui at 69 and Canton at 62 were also past the rule and merely inside the slack. Splitting three of six would have left the other three in breach of the rule the ruling was made to enforce.

**The measurement, for the next person:** of the ten cells, six were over 60 and three of those within two words of the ceiling. A cell that renders at 79 is not "nearly fine"; it is 19 words past the rule and one edit from failing the build.

**Decided by:** a seat, extending a ruling to the cells its own reasoning covers. The three the ruling named are split exactly as ordered; the other three are reported as an extension rather than assumed.

### D430 — Ethereum's answer is restored to the wording the word limit had taken (2026-12-25)

**Decision:** Ethereum's `old_keys` returns to its fuller phrasing — "Validators that have not registered a post-quantum key", "stay locked in the protocol", "a community governance question, with two natural options" — rather than the compressed text it carried for part of 2026-12-25.

**Why:** that compression was never an editorial choice. Adding the credentials freeze of [D419](#d419--the-0x02-only-rule-is-corrected-in-all-three-places-and-the-consequence-it-carried-survives-it-2026-12-25) pushed the cell to 121 words, and the surrounding prose was cut to 79 to fit a limit the single-paragraph shape imposed. Splitting the cell gives the room back, so the words come back with it.

**This is the part of the change a reader would notice**, and it is listed here rather than folded into D428 because it alters what the page says and not only how it is laid out. The other five cells keep their sentences; two needed a connective repaired where a split removed its antecedent, Bitcoin's "knows of none" becoming "knows of no such protocol" and Solana's "and SIMD-0759" losing its "and".

**The room also buys two figures the cell could not have carried this morning**, both verified in the specification rather than taken from the summary that reported them.

**"A long delay" is 16,384 epochs, about 73 days.** `UNREGISTERED_VALIDATOR_WITHDRAWABILITY_DELAY` is 16,384 in the mainnet configuration, under its Izar heading, and `initiate_legacy_validator_exits` sets an exited unregistered validator's withdrawable epoch to the upgrade epoch plus that delay — so it is the figure behind EIP-8530's phrase and not a separate one. A reader can act on 73 days; "a long delay" tells them only that someone looked.

**The day figure is hedged on purpose.** 16,384 epochs is the specification's number; 73 days follows from 32 slots an epoch and a `SLOT_DURATION_MS` of 12000, and the same file carries `SLOT_DURATION_MS_EIP8198` of 10000 as a proposal. The cell therefore says "about 73 days at twelve-second slots", so a reader who meets a shorter slot later can see which half of the claim moved.

**The lock is stated as the consequence it is.** At the upgrade a validator without execution credentials is given the zero execution address, and `withdrawal_credentials` is removed from the `Validator` container outright. So it is not that the credentials freeze: the balance has nowhere to go and the field that would redirect it no longer exists. That is a deadline with a consequence, which is why it earned the space.

**An exit begun before the fork does not shorten the wait, and the cell now says so.** `initiate_legacy_validator_exits` brings an already-initiated exit forward to the upgrade epoch and raises a nearer withdrawal date to the upgrade epoch plus the same 16,384, skipping only a validator that was already withdrawable before the upgrade. The specification states it in its own note as well as its code.

This was first set aside as being about a validator that is moving, while the cell answers for keys that never move. That reading was too literal: a staker who believes an early exit shortens the wait is exactly the reader the cell exists for, and the one thing they can act on is that it does not — unless they complete the withdrawal before the fork, which is the boundary the sentence keeps.

**Found, verified and left out:** a slashed legacy validator keeps its original exit and withdrawable epochs, so `process_slashings` applies its penalty on schedule. It changes nothing a holder can act on, and a cell about keys that never move is not where a slashing timetable belongs.

**Decided by:** a seat. The compression was recorded in D419 as forced by the limit, so undoing it when the limit moved needs no new permission; the entry exists so the two changes read as one decision rather than as a reversal. The two figures and the early-exit sentence are folded in here rather than taken as a fourth number, since they are the same decision about what the cell says once it has room.


### D431 — Glamsterdam is on Ethereum's path as dated timeline context, at a level that denies it is progress (2026-12-25)

**Decision:** the Ethereum upgrade path gains a first step for Glamsterdam, named Gloas on the consensus layer, dated January 2027, at level `not-covered` and layer `other`. It says the fork carries no post-quantum change of its own and is on the path as the date the post-quantum work waits behind, not as a step of it.

**Why:** every post-quantum step the row lists sits behind a fork the row never named. Hegotá showed as "Q1 2027" with nothing saying what Q1 2027 was waiting on, and the row's own detail — correctly — tells the reader that Hegotá has no activation date. A path whose first real milestone is gated by an unnamed, now-dated fork is missing the one thing that makes the rest of it legible.

**The level is the whole difficulty, and `not-covered` is the level that fits.** A scheduled fork with a day and an hour on it is the one item on this path a reader could mistake for post-quantum progress, because it is in a stronger state than anything post-quantum on the row. `planned` would have asserted that mistake in the badge before the sentence had a chance to deny it. `not-covered` means "outside the published plan", and on a post-quantum tracker the published plan is the post-quantum plan, so the badge says the opposite of the likely misreading. Its word is "Not covered" and it sits in the "No plan" colour band, which is the point rather than a cost.

**Two things make that safe rather than merely defensible.** It is the first step on any path on the site to use `not-covered` — the fifty-one others use live, planned, research, production or partly-live — and `legend_line` keys all nine levels from `LEVEL_BANDS` unconditionally, so the badge is keyed on every page that shows it. `na` was the alternative and says less: "not applicable" states that no level fits, where `not-covered` states why.

**The date is upstream's own and nothing was computed.** The mainnet configuration reads `GLOAS_FORK_EPOCH: 505600  # January 26, 2027, 02:40:23pm UTC`; the date is that comment, not a conversion from the epoch. At the same pin `HEZE_FORK_EPOCH` and `IZAR_FORK_EPOCH` are both `18446744073709551615`, the unscheduled value, which is why the step says the post-quantum forks are still unscheduled. One reference carries both this and the Izar delay figure, since they are two lines of one file at one commit; a second id pointing at the same bytes would have been worse.

**The gap existed because our stored copy predated the scheduling commit.** `GLOAS_FORK_EPOCH` was unscheduled until commit `2c9db45badf116acf6b96fb256cdeb47c04a9b1a`, "Schedule Gloas for mainnet (#6010)", of 17 Dec 2026. A seat reading the stored copy found no date and no reason to doubt it. **This is the second time in one day that a stale local source produced a missing or wrong fact, and the first reached the published site for eleven days** — the rule that only 0x02 credentials could register, true when written and reversed upstream on 14 December (D419). An absence found in a stored copy is not an absence; it is a reading of whatever date that copy was taken.

**A prose cross-reference to a step number survives no insertion.** The frames step said "leaves retiring the key to a later upgrade (step 5)", and inserting ahead of it made the placeholder step 6; the sentence was corrected in the same change and the rendered list read to confirm it. The test that pinned the frames step at `path[0]` was also positional and now finds it by its `[[std:eip-8141]]` marker instead, asserting exactly one match. Both are latent traps for every future path, not faults of this one, and the second is why a positional assertion about an ordered list is worth replacing on sight.

**The question was decided twice, and the premise is what moved it.** It was put on the footing that the site lacked the date and answered yes; it was then re-put on the footing that the row already carried the date and answered no, and the step was taken back out; it was re-put a third time on the verified facts and answered yes again. Nothing about the fork changed between the three answers. The premise was load-bearing and wrong in the middle, which is the whole of why the answer moved, and it is recorded here because an entry that showed only the final yes would hide the one thing worth learning from it.

**Whether the row already carried the date was asserted twice and wrong both times**, in opposite directions, before anyone read the row. It carries neither the epoch nor the date anywhere — not in the data, the built pages, the figures or the references — and its activation detail says Hegotá has no date, which is true of Hegotá and says nothing of Glamsterdam; telling a reader there is no date is the opposite of covering it. A fact can be new to our sources and still add nothing to our page, and those are two different checks: one reads the upstream project, the other reads what the row already says. The second is settled by reading the site, everywhere the site says things.

**Alternatives considered:** leaving Glamsterdam out, on the ground that a fork with no post-quantum content is not this tracker's subject whatever its date. That ground is defensible and was never the one the step was taken out on — the removal rested on the premise that the row already carried the date, and when that premise failed there was nothing left holding it. It is recorded because it remains the argument anyone reopening this should have to answer, and because a decision reinstated on corrected facts is not the same as one that was never doubted.

**Decided by:** the maintainer, who reinstated their original ruling once the facts were corrected. The level, the layer, the wording and the reference treatment are a seat's, accepted.

### D434 — Yubico's post-quantum beta is for a new YubiKey, so the YubiHSM 2 stays at none, and the YubiKey gets no row in an existing category (2026-12-27)

**Decision:** the YubiHSM 2 row on the HSM page keeps its keys level `none`. Its cell now cites Yubico's post-quantum beta page and the module's own library code, and says the beta covers a new YubiKey, not the YubiHSM.

**Why the beta does not lift the row:** every Yubico source ties the beta, and its ML-DSA and ML-KEM, to a next-generation YubiKey on a new secure element, for testing and not production. None of them names the YubiHSM. The module's algorithm table and the algorithm list in Yubico's `yubihsm-shell` library, read at its latest commit, list no post-quantum algorithm.

**A reader will assume that a post-quantum beta at Yubico lifts the Yubico row, and the cell now says why it does not.** The only YubiHSM post-quantum mention stays the "YubiHSM roadmap" line of the November 2026 Capital Markets Day, with no algorithm and no date, which the row's detail already records.

**Neither Yubico page shows a date to a reader, so both references stay undated ([D259](#d259--a-source-with-no-publication-date-of-its-own-says-undated-2026-12-19)).** Both were read in a browser as well as fetched. The beta page's "November 3, 2026" is the day the beta opened, not the day the page was published, so it goes in the cell and not in the reference's date. Dates found only in a page's hidden metadata were not used, since no ruling makes them count.

**The cell was kept to 60 words ([D60](#d60--short-paragraphs-everywhere-2026-12-11)).** A layer cell renders as a list item, so `tests/test_paragraph_length.py` does not count it, and its text must be one string. The rule was applied anyway: the list of classical algorithms the table names was dropped, and the FIPS numbers moved to the beta page's reference title.

**The YubiKey gets no row in any existing category.** This is not a ruling that it is out of scope. Whether it gets a category of its own is open and being assessed separately; this entry gets a Status line when that is settled.

**Why no row in an existing category:**

- it is mainly an authentication key (FIDO2, passkeys, PIV, OpenPGP), and the hardware-wallets page tracks keys that sign coin transactions;
- the beta page's "digital wallets" does not say crypto-asset wallets, and Yubico's YubiKey 5.8 page uses the phrase for digital identity wallets;
- the post-quantum key is a beta for testing, and Yubico names neither its chip nor a parameter set, so an enclaves row would have nothing to hold.

**One chain already relies on a YubiKey, and that is the case against.** Sui's documentation names a YubiKey external signer for Sui transactions and says it cannot sign with ML-DSA-65 yet; the Sui row already cites it.

**Revisit when** a chain or custodian documents using the post-quantum YubiKey, or Yubico names crypto-asset wallets or parameter sets for it.

**Status:** the open question is answered by [D442](#d442--passkey-authenticators-get-a-category-of-their-own-under-wallets-rating-the-authenticator-alone-2026-12-27) (2026-12-27): the YubiKey gets a row on a new Passkey authenticators page, not in an existing category, so the reasons above still stand.

**Alternatives considered:**

- a hardware-wallets row at level `testing`, rejected because the device is not a wallet and no source says it signs coin transactions;
- an enclaves row for its secure element, rejected because Yubico does not name the chip.

**Decided by:** the maintainer, for the YubiKey, accepting a seat's recommendation. The YubiHSM wording and its references are a seat's, accepted by the team lead.

### D435 — Nine news items of 23 to 27 December: six rows updated, no level moved, and X Layer read on its own chain (2026-12-27)

**Decision:** a batch of nine news items sent by the maintainer updates six rows and moves no level. OKX, Cloudflare, Aptos, Utila, Injective and Sui gain dated text and references; two items change nothing on the site.

**What each item did:**

- **X Layer (OKX's layer 2), "post-quantum signature verification is now live on our mainnet", 23 Dec.** The OKX row said X Layer mainnet was unchanged, which was no longer true. Its chain-support cell now says that, as of 27 December 2026, mainnet answers calls to precompiles that verify ML-DSA-65 and SLH-DSA-SHA2-128s signatures, which a contract can call. The level stays `none`, because that layer grades the exchange's own deposits and withdrawals, and its listings show no post-quantum chain or address type.
- **Cloudflare, "Project Quantum Leap", 3 Dec.** The row's milestone rested on a 1 December post whose only support for the 2027 date was a later update line. The milestone now cites the announcement itself, and a detail gives its dated plan (end of 2026, Q1 2027, Q2 2027, 2027); no layer moves, because the post predates and agrees with the documentation the layers rest on.
- **Aptos, "ML-DSA-44 is now on Aptos devnet", 26 Dec.** It confirms what the row already said from code and feature flags, so the detail only adds that Aptos now says it on its own channel. The flags were re-read on 27 December with the same result, so the existing reference's access date moved rather than a new reference being added.
- **Utila, "another post-quantum proof of concept", on Sui, 24 Dec.** No primary material stands behind the post: Utila's roadmap page, unchanged since 3 December, describes no proof of concept, and the earlier one the post implies was not found. That absence is what the new detail records; chain support stays `planned`, because a proof of concept is not support for a chain.
- **Injective, IIP-729 "Frontier", 24 and 25 Dec.** Two details and a shorter milestone record the proposal and its result; both layers stay `planned`, and move to `testing` only when Frontier is public. The `params` note no longer says ML-DSA-65 was named "as media report it": the 4 December source is Injective's own article.
- **Sui, ecosystem apps, 23 Dec.** A detail records the post's claims about Cetus, Perpsplexity, Blast, Suilend and Bluefin in the register of the 18 December recap: a capability or a claim, not recorded use.
- **"SHRINCS Explained", reached through a personal account, 24 Dec.** No change: the Bitcoin row already carries SHRINCS and BIP 363, which is still an open draft. The account holder is not named anywhere.
- **"P-256, Workhorse Elliptic Curve, Dies at 29", 7 Dec.** No change. It is satire on a personal blog, partly drafted with AI by its own disclosure, and carries no primary fact; the maintainer ruled that it stays off the site.

**X Layer was read on its own chain, and three endpoints agree.** A known-valid test signature of each scheme verifies, the same signature with one byte changed fails, and an unused address beside them answers nothing. The verifiers first answer at block 79,229,500 (23 December, 04:02 UTC), which is 2,500 blocks after the activation height in the hard fork's release note; why is not established, and the row states both figures without reconciling them.

**The read follows the existing form for a chain read, so it set no new policy.** It is cited as an ordinary reference, titled with what was read and at which block, as the BNB Chain read behind [D270](#d270--bnb-chains-accounts-layer-moves-to-testing-on-the-chains-answer-not-the-announcement-2026-12-21) was. It used three endpoints, two of them not operated by OKX; which node software stands behind those two could not be seen, so the reference says that much and names no client.

**What the X Layer reading claims and what it does not.** A cryptographer's review settled the wording: both names are accurate (pure ML-DSA with an empty context is FIPS 204; SLH-DSA over a 32-byte message is FIPS 205), the claim is dated because the verifiers rest on a configuration switch rather than a hard fork, and one vector pair shows the verifiers are live, not that they are correct. The example transaction OKX links could not be traced, so the row does not say it used a verifier.

**The Injective vote is read from the chain, and the chain reads differently from the post.** Proposal 729 is a text proposal, so it executes nothing. It passed on 27 December with 99.3% of yes-or-no votes, the "99%" of Injective's post, but 40.6% of the votes cast were abstentions, so yes was 59.0% of the votes cast; the row gives both figures, and the 25 December post is not cited because the chain is the better source.

**Open points, recommended and not done:**

- Sui: find the addresses of Blast's bots and Cetus's transaction and check them by named account, the method the Sui row's earlier reads recorded. That would settle whether post-quantum signatures are used beyond the two launch accounts. It was not put to the maintainer.
- Utila: the earlier proof of concept, and what the Sui one tested.
- X Layer: the cause of the 2,500-block gap.

**Alternatives considered:**

- moving Injective's layers to `testing` on the passed vote, refused because a text proposal launches nothing;
- citing the posts for X Layer and Injective, refused where the chain could be read instead;
- keeping the Aptos read's old date and adding a reference for the re-read, refused because the finding was identical.

**Decided by:** an assistant default, accepted by the team lead. The P-256 ruling is the maintainer's.

**Status:** the SHRINCS explainer item was taken up afterwards: [D437](#d437--shrincs-explained-is-cited-on-the-shrincs-algorithm-page-beside-bip-363-2026-12-27) cites it on the SHRINCS algorithm page, beside BIP 363.

### D436 — X Layer gets a Blockchains row, at Partly live for accounts, and its old keys are "Not stated" (2026-12-27)

**Decision:** X Layer, OKX's layer 2, gets a row on Blockchains, taking the page from 101 rows to 102. Accounts are **Partly live**, consensus is **None**, and the Old keys label is **Not stated**. This closes the follow-up [D234](#d234--twelve-priority-chains-added-and-the-four-claims-that-had-to-be-checked-first-2026-12-18) left open, where X Layer was the twelfth chain on the priority list and the only one still missing.

**Why Partly live:** mainnet has verified ML-DSA-65 and SLH-DSA-SHA2-128s signatures since 23 December 2026, read on the chain itself ([D435](#d435--nine-news-items-of-23-to-27-december-six-rows-updated-no-level-moved-and-x-layer-read-on-its-own-chain-2026-12-27)). The legend's Partly live covers "an optional or experimental feature": OKX's code labels the ML-DSA verifier experimental, and only a contract account can use either verifier. Ordinary accounts still sign with ECDSA.

**Why consensus is None:** a trusted sequencer orders blocks and withdrawals settle through AggLayer pessimistic proofs. Neither OKX's post-quantum roadmap nor its explorer page names a step for those keys.

**Why the old keys are "Not stated", and not "Replaced":** the contract that switches an account's ECDSA key off is published and verified, and its behaviour was confirmed on the chain.

- An account delegates by EIP-7702 to a contract OKX has approved, and that delegate switches the ECDSA key off; the node then refuses the key's transactions and authorisations.
- Switching it back on has no condition, so the account can restore ECDSA through its delegate.
- The only approved delegate's source is unverified, so nothing published shows that a post-quantum key controls the account once ECDSA is off.

"Replaced" would fit the policy contract alone, but it asserts that the post-quantum key can hand authority back. **The label follows what is documented, and changes when the delegate's code is published.**

**The verifier wording was checked by a cryptographer.** Both names are accurate, the live claim is dated because it rests on a configuration switch rather than a hard fork, "experimental" is said of ML-DSA alone, and the libraries are named with their pre-1.0 versions. The code cited is the commit OKX's hard fork release builds, not an earlier stored one.

**The chain row cites the OKX row's references directly** (the release and the chain read), with no copies, as Abelian and NEAR already cite references from other categories. It carries no X handle: X Layer's account is not yet in the verified account graph, so under [D111](#d111--a-row-with-no-checked-channel-leaves-the-field-out-2026-12-13) the field is left out rather than guessed. It carries no market-cap id: no CoinMarketCap entry was matched to it, which is left for a later change.

**Tests carry the new scope, and no assertion was weakened ([D26](#d26--test-edits-counts-and-fixtures-need-no-question-2026-12-11)):** the chain count in `tests/test_data.py` and `tests/test_coverage_data.py` goes from 101 to 102, and `DEFERRED_PROJECTS` in `tests/test_chain_rechecks_73.py` is now empty. The test class that reads it now checks nothing, and its own docstring says to delete it once the deferred projects have rows; that is left to a later change.

**No page is added.** A Blockchains row renders on the Blockchains page; only chains with their own prose file get a page of their own. So the sitemap keeps its 79 URLs, and only the Blockchains page's date moves.

**Alternatives considered:**

- keeping X Layer inside the OKX row only, refused because a live mainnet chain would sit under an exchange;
- accounts at Live, refused because the verifiers are labelled experimental and no ordinary account can use them;
- Old keys at "Replaced", refused as above.

**Decided by:** the maintainer approved the row and the Partly live level. The consensus level, the Old keys label and the wording are an assistant default, accepted by the team lead.

### D437 — "SHRINCS Explained" is cited on the SHRINCS algorithm page, beside BIP 363 (2026-12-27)

**Decision:** "SHRINCS Explained", an interactive explainer of BIP 363 by The Bitcoin Dev Project, is cited on the SHRINCS algorithm page. It sits beside BIP 363 on the sentence that gives the smallest stateful signature, and never alone behind a claim. The Bitcoin page shows the same summary, so it carries the citation on the same sentence. The entry's sizes and their reference are unchanged.

**The maintainer's ruling named a lesson that does not exist.** The ruling was to add the explainer as further reading on the hash-based signature lesson, if the material is worth it. There is no such lesson, and no page has a further-reading convention.

**So the reference on the algorithm page was chosen as the nearest form that needs no design change.** A further-reading field would be a new rendering convention, which is a design change and was not approved. This is an assistant decision under the maintainer's ruling, accepted by the team lead, and the maintainer may reverse it.

**Why the material is worth it:** a cryptographer checked it against BIP 363 version 0.2.0 and found no misleading divergence.

- Every size matches: a 48-byte public key, stateful signatures of 548 to 4,615 bytes, stateless signatures of 5,777 bytes, and an 82-byte secret key.
- The fallback cases, the rule to save state before signing, and the key of the stateful message hash all match the draft.
- It is maintained, since it already gives the 4,615-byte maximum the draft adopted on 15 December; its lessons link the draft's own sections, and it sells nothing.

**Two caveats are in the reference's title:** its links to the BIP point at the working group's unpinned copy, so their target can move, and its worked examples use toy values, which it labels as such. It shows no date to a reader, so the reference is undated.

**The explainer loads an analytics script.** That is noted and is not a reason to refuse the link: the site already links to many external pages that it does not control.

**Alternatives considered:**

- a further-reading field on lesson or algorithm pages, refused as a design change that was not approved;
- leaving it off, refused because it passed the check and the maintainer's ruling was to add it if worth it.

**Decided by:** the maintainer ruled to add it if the material is worth it; the placement is an assistant decision under that ruling, accepted by the team lead.

### D438 — A written review of the Bitcoin page, applied where its primary source confirms it (2026-12-27)

**Decision:** the corrections in a review of the Bitcoin page (as it stood on 25 December, reviewed on 27 December) were each re-read at their primary source, and applied where the source confirmed them. The review was itself prepared with an assistant, so every claim in it was treated as a lead and nothing went on the site because the review said so. The Accounts level does not move: `planned` means "on a roadmap or in a proposal", and both current drafts offer SHRINCS.

**Applied, each against the source named:**

- **SHRINCS's largest stateful signature is 4,615 bytes, not 4,619.** Commit `c2072dd` of the BIP-363 pull request (15 Dec 2026) narrowed the leaf index from 64 to 32 bits, taking `1 + 16 + 8 + 4594` to `1 + 16 + 4 + 4594`, and the draft still calls itself version 0.2.0. AL-0085 is pinned to the head `19e3902` under [D195](#d195--every-github-reference-names-a-commit-whatever-its-kind-2026-12-17), where 548, 5,777, 48 and 2^40 were re-read unchanged.
- **4,615 is the upper bound of a stateful signature.** The BIP lets the signer choose the tree: an unbalanced tree makes each stateful signature larger than the last, a balanced one gives larger signatures of constant size. The notes say so, and the summary says SHRINCS is built from XMSS and SPHINCS+, not from SPHINCS+ alone.
- **Upgrade path step 1 and the milestone no longer rest on the 7 December design.** Step 1 names the P2MR output that Waystone and Hashstone both adopt, and the milestone says which of the two has published draft BIPs and code.
- **The parameters drop "optional P-521 leaf"**, which describes the superseded two-leaf design. In Waystone P-521 is a key type inside the one leaf type.
- **Waystone's key types gain the secp256k1 variants** its post lists: each of its three key types may add "a secp256k1 … public key and signature". They are added in the cell, the 17 December bullet, the diagram and its description. The diagram's height moved from 835 to 868 and it draws no new magnitude, so [D424](#d424--a-figures-drawing-and-its-description-must-state-the-same-magnitudes-2026-12-25) is unaffected.
- **"The steps above"** was right on the Blockchains page, where the path renders before the details, and wrong on the chain page, where it renders after them. The sentence now names "the upgrade-path steps", which reads true on both.
- **The dated proposals are in date order.** No decision fixed the order, and the 17 December Waystone bullet sat last, so the 19 December Hashstone bullet referred to Waystone before introducing it.

**Applied, though the review had it otherwise:**

- **P-521 signatures: 131 or 132 bytes.** The Waystone and Hashstone posts both say 131. Hashstone's own draft specification, the only published one, fixes 132 (`len(sig) ≠ 132` fails), as libp521 does. The page states both and does not guess why the posts differ.
- **Gregory Maxwell's "~29 times".** The review called the row's paraphrase confirmed, but his 29 and his 20 match public key plus signature, and by signature alone the factor is about 44. The row now quotes him.
- **The 33% and the 7.7%.** The Chainalysis article linked from its X post was read, and it does carry the fall from 35.9% to 33%, so the exposed-keys page no longer says that article could not be read. Both pages now say the 33% is a whole-chain share by an undisclosed count, against a floor read from the largest addresses.

**Also corrected while the sources were open:**

- "Safe against a weakened secp256k1" was the Waystone authors' phrase, stated as the site's own. It is now attributed and narrowed: a break specific to that curve, not a quantum computer.
- A Waystone hybrid is a key type where both signatures must verify, and only the SHRINCS key types give post-quantum protection.
- The first SHRINCS draft's reuse warning now says reuse lets an observer "produce forgeries", the BIP's own wording, rather than "forge a new one".

**The 19 December quotation names its author.** A new 19 December bullet quotes Pieter Wuille, who posted the Waystone proposal, that it is "a proposal to migrate to secp521r1" and "isn't a PQC migration to begin with". It was read in its thread, where it answers an argument about BIP-361 Phase A, and both clauses are quoted so his reason travels with the remark. He is named under [D345](#d345--an-author-is-named-a-person-whose-post-is-the-evidence-is-described-by-role-2026-12-23): an author cited as author, speaking about his own proposal.

**The Accounts cell is rewritten as the page's summary, by the maintainer's ruling of 27 December 2026.** The review asked for a short answer at the top of the page, and a chain-page lead cannot carry one, since it cannot cite and may hold no digit ([D382](#d382--a-dedicated-chain-page-derives-every-figure-and-may-state-none-2026-12-24)). The cell can, so its 200 words became 58: no design is agreed, both drafts add P2MR with P-521, SHRINCS or both, only Hashstone keeps standalone secp256k1, and P-521 is not post-quantum.

- **The maintainer's condition was that nothing is lost.** Every clause of the old cell was listed and found again in the details or the milestone, on the chain page and in the Blockchains details alike.
- **Three clauses had no home and gained one.** BIP-363's submission and numbering on 10 and 15 December get a dated bullet. The CHECKSIGMUX draft's separate repository and missing reference code join the Waystone bullet, and Hashstone's reference code and test vectors join its own bullet, which keeps the symmetry of [D384](#d384--the-bitcoin-row-states-the-two-designs-bip-and-implementation-status-symmetrically-2026-12-24).
- **The level stays `planned`**, and the cell keeps the cryptographic wording: draft BIP-363, P-521 not post-quantum, and nothing that puts P-521 and SHRINCS at one security level.

**Rejected or only partly applied, and why:**

- **A summary as a lead above the sections:** refused by D382, for the reason above, and answered by the Accounts cell instead.
- **A comparison table of Waystone and Hashstone:** D382 rejects "a structured `proposals` list on the row for the page to tabulate". The table's values were checked all the same, and its Hashstone code entry was already out of date, with six open pull requests on the fork rather than two.
- **Collapsing the scheme details and the references:** the references fold is the proposal the maintainer refused in [D399](#d399--refused-a-pages-sources-fold-behind-a-click-2026-12-25), and the scheme details are not what makes the page long.
- **Shortening the references that carry paragraphs:** their titles hold facts no row repeats, so a shorter title would lose them.
- **"As published by Bitcoin":** the upgrade-path heading is built from the row's name for every row, so no Bitcoin data can fix it. The maintainer gave it to the design seat's render rewrite, as an optional per-row field that lets Bitcoin read "as proposed in separate drafts".
- **"Published by: Bitcoin"** stays. It is the BIP series' `body` in `standards.json`, the same convention as "Ethereum" for the EIPs.
- **"Signature vs ECDSA (64 B)"** stays. A raw secp256k1 ECDSA signature, r and s, is 64 bytes, and DER's up to 72 bytes is an encoding; no Bitcoin-page sentence calls 64 bytes Bitcoin's on-chain ECDSA size.
- **A later release of the SHRINCS security analysis:** it was suggested that the figures resting on three conjectures date from the 23 December release. The analysis repository's first commit, `ab7a435` of 18 November 2026, already states them, so the entry dated 24 November stands unchanged.

**Decided by:** the maintainer asked for the review to be applied where it is relevant and confirmed. The verification, the wording and the rejections are a seat's, under the run orchestrator; the cryptographic points were checked by a cryptography review.

### D440 — A written review of the Ethereum page, applied where its primary source confirms it (2026-12-27)

**Decision:** a review of the Ethereum page, as it stood on 25 December and reviewed on 27 December, was read item by item at its primary sources. Each change below rests on a source read on 27 December. The review says it was prepared with an assistant, so every claim in it was a lead and none was applied on its word.

**Applied, each against the source named:**

- **The attester slashing pause is on the path and in the details.** EIP-8560 is in Last Call until 6 January 2027. The mainnet configuration sets `ATTESTER_SLASHINGS_DISABLED_EPOCH: 501248` and dates it 7 January 2027, 06:27:35 UTC, until Izar. Proposer slashings continue.
  - The path step follows D431: level `not-covered`, so the badge cannot be read as post-quantum progress. Its layer is `consensus`, because that is the only layer it changes.
  - The detail gives the EIP's reason and the three client releases that implement it. The operator advice is attributed to the clients' own release notes.
  - CH-1203 gains the configuration line, since it already pins that file at a commit that holds it (D431's one-file-one-reference rule).
- **Hegotá's scope is stated as decided.** All Core Devs Execution #251 scheduled EIP-7851 and EIP-8151 on 17 December. Two details that said "the same call" had drifted away from the call they meant, and now follow it again. The Hegotá meta-EIP, last changed on 11 December, still lists the opposite, and the row says so.
- **The EIP-8483 fee is gone.** All Core Devs Consensus #194 chose a zero fee on 22 December, and the draft removed `PQ_REGISTRATION_REQUEST_FEE` on 26 December. The registration diagram drops "a fee" and "the fee is not refunded" from two boxes and from its description. It was re-rendered at the same 524 × 888.
- **Izar is staged in two upgrades.** The corrected transcript of #194 agrees a small upgrade about 1,000 epochs before Izar that stops processing key registrations.
- **Two path steps follow the plan as it reads now.** Its leanSPHINCS aggregation and leanDA step now sits in a later fork after leanVM, not at Izar. Its J* placeholder no longer carries the retirement of ECDSA. Each step says what the 14 December version said and what the page says now.
- **The consensus devnets are dated.** ethPandaOps archived the pq-devnet series on 14 December. The consensus cell now says the two families "have run". Its level stays `testing`/`devnet`, by the maintainer's ruling of 27 December 2026, with a recheck around 3 January 2027: if no post-quantum consensus devnet runs then, the cell drops to `planned`.
- **The plan's 2029 baseline and MV-PQ are in the past tense.** The page read on 27 December shows neither. That page has no date of its own; "Last updated 26 Dec 2026" is the site-wide footer. So its reference is undated (D259), and the row says "read on 27 Dec".
- **0x00 validators: both readings are kept, each with its source.** The Izar specification still gives such a validator the zero execution address. The Foundation's plan calls what happens to that stake "still open". One does not refute the other.
- **The registration contract's mid-January date is recorded as a target.** The plan calls it "a date that is not decided yet", and its diagram says its dates are not yet checked against published sources.
- **The leanXMSS sizes are in the EIP-8483 detail, not in a table.** The detail gives a 40-byte public key and a 2,264-byte proof of possession, and says the sizes come from a draft of a scheme still under audit. The maintainer chose this over a table on 27 December 2026. A table would need algorithm entries of their own, or rows on the shared `hash-based-other` entry.
- **PQ Orbit is the design's one name.** "pq-orbit" stays only where the text names the Ethlabs post, and EIP-8558 is named where the design is defined. The three sets of seat counts stay distinct, because they differ.

**Corrected, a factual error in the row:** a detail said EIP-8141 kept the leanSPHINCS verifier at 23,500 gas when it lowered the frame base cost on 18 December. On that day the verifier was at 21,200 gas, with a 36-byte key and a 5,646-byte signature. 23,500 gas, the 40-byte key and the 6,772-byte signature arrived on 20 December, and the detail giving them now cites that commit (CH-1230) rather than two sources of 11 December.

**Rejected or only partly applied, with the reason:**

- **A summary and a timeline at the top of the page:** not applied. Chain-page prose may carry no digit or reference (D382), so either one needs a renderer change.
- **Collapsing the scheme details:** not applied. D399's reason, that the evidence stays open, applies to them as well.
- **Sorting the published record by date:** not applied. The page shows the row's order and says it is not a ranking (D381). Only the local move that restored "the same call" was made.
- **"Compiled from EF pages and draft EIPs" in place of "as published by Ethereum":** only partly applied here. The heading is shared code, and the maintainer ruled that a per-row `path_by` field sets it. For Ethereum it will read "as compiled from the Ethereum Foundation's plan, draft EIPs and the consensus specifications": an assistant application of that ruling to the second row it covers, approved by the orchestrator. The design seat sets it in its own commit.
- **A client developer's estimate at #194 that Izar could not come before late April:** not carried. It is one participant's view, and the plan already gives Izar "Q1/Q2 2027" with the date open.
- **The meeting bot's summary of #194:** not cited, because it is machine-written. The corrected transcript is cited instead.
- **Daisugi:** not added. Its leanSPHINCS check is an account's own contract, which D171 does not count as a protocol feature (D441).
- **The 7 January pause in Node upgrades:** not added, by the maintainer's ruling of 27 December 2026. That page lists post-quantum releases, and the pause defends BLS keys instead.

**Open points:**

- Recheck after the All Core Devs Execution call of 29 December, the target for the Hegotá specification freeze. Its chair said the date "cannot be guaranteed".
- Recheck the consensus level around 3 January 2027, as set above.
- Add a dated timeline event for the attester slashing pause once it activates on 7 January 2027.
- Whether leanSPHINCS and leanXMSS get algorithm entries of their own, which would allow a size table, is a scope question still to be put.

**Status (2026-12-30):** the first open point is closed by [D466](#d466--ethereums-29-december-fork-reorder-is-applied-heze-and-izar-come-before-bogotá-the-frame-transaction-fork-2026-12-30). The specification was not frozen at the call of 29 December, and its chair put the last opportunity two weeks later.

**Decided by:** the maintainer, on 27 December 2026, for the consensus recheck, for leaving Node upgrades out and for sizes in the details rather than a table. The corrections, the wording and the source treatment are a seat's, applied under the orchestrator's brief and accepted. The Accounts level is D441.

### D442 — Passkey authenticators get a category of their own, under Wallets, rating the authenticator alone (2026-12-27)

**Decision:** a new category, Passkey authenticators (`passkey-authenticators`, reference prefix `PK`), sits in the Wallets section after Smart-contract wallets. It lists 18 security keys, platforms and password managers that hold passkeys, with three counted layers: `passkey-signing`, `smart-card-keys` and `attestation`. The sitemap gains one URL, from 79 to 80.

**What each layer reads, as the maintainer approved it on 27 December 2026:**

- Passkey signing: whether the authenticator creates passkeys that sign with a post-quantum algorithm. Live means a released product does, by the vendor's own statement or code; testing means a beta, a partner pilot or a developer build. It rates the credential only.
- Smart card keys: post-quantum PIV or OpenPGP keys on the same device; n/a for a provider with no card interface.
- Attestation: whether the signature an authenticator adds at registration is post-quantum; not covered means the vendor states it stays classical.

**Why attestation is its own layer:** it signs once, at registration, and only proves the device model. Breaking it could let a fake device look genuine, but forges no existing passkey, so it cannot share a level with the credential.

**Why a level here never moves a chain or wallet level:** an account controlled by a passkey is post-quantum only when the authenticator signs with ML-DSA and the chain or contract verifies it. No row on the site records the second yet. The notes say so, citing RFC 9964 and WebAuthn Level 3, and the category links back to the 11 rows where a passkey controls an account.

**The notes carry two limits on what "live" means, both reviewed by a cryptographer:**

- The algorithm is fixed when a passkey is created. An authenticator takes the first algorithm in the site's list that it supports (CTAP 2.3), so a site that lists ES256 first, or a tampered browser, ends up with a classical passkey. An earlier wording, that a site also accepting ES256 could "downgrade" an existing ML-DSA passkey, was rejected as wrong.
- The PIN exchange and PRF outputs of every CTAP 2.3 key travel under P-256. A recording forges nothing but could later reveal those outputs. Nothing is said about the hybrid tunnel's linking to a synced browser, because it was not analysed.

**Four borderline calls, accepted by the maintainer, each stated in its cell:**

- 1Password at live, although creation is not supported on iOS or the native macOS autofill;
- SoloKeys at testing for both layers, although the code is in source only and no release since August 2022 carries it;
- Swissbit at testing, for a partner evaluation platform that names no algorithm;
- Token2's attestation at not covered, because Token2 states its new keys keep an ECDSA attestation authority.

**Six vendors were searched after the design and each got a row:** KeePassDX at live (release 4.5.4, and its current code), HYPR at testing (a preview), Bitwarden at planned (code merged behind a feature flag, in no release yet), OneSpan at planned, HID Crescendo and Kensington at none.

**Why Bitwarden is planned, not testing:** code merged behind a feature flag and in no release is not a public beta, a partner pilot or a developer build its users can run. SoloKeys differs, because the owner of its developer model can build and flash the code. This applies the approved reading of testing, and the row is revisited at Bitwarden's next release.

**Two standard ids needed a validator pattern:** `webauthn-3` and `ctap-2-3` were approved, but `STANDARD_ID` admitted neither. One alternative was added for each, `webauthn-<n>` and `ctap-<n>-<n>`; it extends the validator, weakens no check, and changes no renderer.

**Tests carry the new scope, and no assertion was weakened ([D26](#d26--test-edits-counts-and-fixtures-need-no-question-2026-12-11)):** the category counts go from 21 to 22 and the chart pages from 22 to 23, the table-filter list gains the page, and `tests/test_passkey_authenticators.py` guards the layers, the absence dates, the two notes and the link-back.

**Alternatives considered:**

- one cross-category gap line instead of a category, the assistant's first recommendation, refused by the maintainer;
- rows in Hardware wallets or Secure enclaves, refused in [D434](#d434--yubicos-post-quantum-beta-is-for-a-new-yubikey-so-the-yubihsm-2-stays-at-none-and-the-yubikey-gets-no-row-in-an-existing-category-2026-12-27);
- attestation folded into passkey signing, refused for the reason above.

**Decided by:** the maintainer chose to build the category and approved its layers, their readings, the four borderline calls and the ids, PK-0001 to PK-0025. The six vendor rows and their levels are assistant defaults accepted by the team lead, Bitwarden's as an application of the approved reading. The validator pattern is an assistant default, accepted by the team lead under the maintainer's approval of the two ids.

### D443 — An upgrade path can say who ordered its steps, where no single body published them (2026-12-27)

**Decision:** a row with a path may carry `path_by`, a plain label that replaces the parenthesis after "Upgrade path". Without it the heading keeps "as published by <row name>", on the Blockchains page and on a chain's own page alike.

**Values:**

- Bitcoin: "as proposed in separate drafts". No Bitcoin body published an order: the steps are separate draft proposals.
- Ethereum: "as compiled from the Ethereum Foundation's plan, draft EIPs and the consensus specifications". The path combines Foundation pages, draft EIPs and the specification's configuration.

**Why a field and not a new default:** for the rows whose own project published the order, "as published by" is right. The maintainer chose an override on the rows where it is wrong over a change to every chain's heading.

**How it is held:** `_check_path` refuses `path_by` on a row without a path, as it refuses `old_keys` there. It also refuses a digit, a reference or term marker, or a tag: the heading is a label, and the steps beneath it carry the dates and the sources.

**Alternatives considered:** rewording the heading for every chain, refused by the maintainer.

**Decided by:** the maintainer on 27 December 2026, for the field and for Bitcoin's value. Ethereum's value is an assistant application of the same ruling, which the maintainer can reverse. The validator's rules are an assistant default.

### D449 — The exposed-keys comparison says what each network-wide count measures, and the DefiLlama row keeps its 17 December figure (2026-12-28)

**Decision:** on the exposed-keys page, the "How the method differs" cells of the DefiLlama and Chainalysis rows say what each source counts and when, from the sources read live on 28 December 2026. DefiLlama splits its count into reused addresses, P2PK, Taproot and other, and treats a hashed address as exposed after its first spend. Chainalysis measured over about a week from 3 December, counts coins unmoved for ten years as lost, and does not say which address types it counts as exposed.

- The rest of the gap between 28.5% and 33% is left unexplained, because neither source gives enough method to trace it.
- The section's fixed prose no longer calls the Chainalysis figure "dollars that moved": two of the three figures are whole-chain shares. The phrases that the tests pin are kept.
- The DefiLlama row stays at 28.5% with its own date, 17 December, although the live page showed 27.1% for 27 December. Refreshing it is a separate change with a re-dated reference.

**Why:** the two network-wide figures differ by 4.5 points, and the page did not say why. The table should explain the difference only as far as the sources support. The figures were not in question, so no count changes.

**Alternatives considered:** a paragraph under the table instead of the table cells; refreshing DefiLlama's figure in the same change.

**Decided by:** the maintainer asked for the explanation. The run orchestrator ruled on the fixed prose and on keeping the 17 December figure, on the seat's recommendation.

### D466 — Ethereum's 29 December fork reorder is applied: Heze and Izar come before Bogotá, the frame-transaction fork (2026-12-30)

**Decision:** the Ethereum row, its path and the pages that name Ethereum's next forks follow the reorder that All Core Devs Execution #252 made on 29 December 2026. Validators move to post-quantum signatures before accounts. Key registration (EIP-8483) leaves Hegotá for a small execution fork that ships with Heze, and the frame-transaction fork is Bogotá.

- **Naming:** steps and cells about what comes next say Bogotá, with one clause explaining the rename. Past events keep "Hegotá", such as "#251 scheduled it into Hegotá". Reference titles, and sentences that report what a dated source said, stay as published.
- **Path order:** the 7 January slashing pause, Glamsterdam, Heze with key registration, Izar, Bogotá with frame transactions, then the later steps. A sentence that pointed to "step 7" now names the retirement step instead (D431).
- **Milestone:** the ruled text, "Bogotá (frame transactions) aimed at end of Q1 or early Q2 2027; Heze and Izar before it, dates open", is shown with its time phrase moved to the front, as D153 requires: "End of Q1 or early Q2 2027, the aim for Bogotá (frame transactions); Heze and Izar before it, dates open". Its date stays 2027-03, and each path step keeps its own date.
- **A quote from Vitalik Buterin is carried:** what he told #252 about elliptic curves and pairing-based curves, attributed to him. Beside it, the Foundation's updates page reports that his team had no feasible attack, in the spirit of D460.
- **Sources:** the corrected #252 transcript, the 28 December consensus testing call (#109) on dropping the registration cutoff fork, and the Foundation's plan and updates pages read on 30 December. No mainnet date is set: the consensus specifications still leave Heze and Izar unscheduled.
- **Ethereum Institutional** brought the reorder to our attention and is not cited. It says it is not the Ethereum Foundation, so it is a lead only (D330), and every claim was checked at the call records and the Foundation's pages.

**Why:**

- Naming: "Bogotá ahead, Hegotá history".
- Order: D167, the project's own order.
- Milestone: kept at 2027-03, since it rests on a chair's aim and not on a scheduled fork.
- Quote: it explains the reorder.

**Alternatives considered:** renaming every mention of Hegotá, or none; keeping the old step order; moving the milestone date into Q2, or making Izar the milestone; leaving the quote out.

**Decided by:** the maintainer, on 30 December 2026, on a research seat's reading of the All Core Devs transcripts and pq.ethereum.org.

## Design, accessibility and theme


### D292 — A category may name its own "signatures today" column (2026-12-22)

**Decision:** the column that shows a row's `today` list keeps the heading "Signatures today"
everywhere except where a category names it, through `TODAY_HEADINGS` in `pqsite/render/category.py`.
Rollup proofs names it "Classical today". The header and each cell's mobile `data-label` both read from
that map, so the two views cannot drift apart.

**Why:** the heading was hard-coded in two places and had become wrong on Rollup proofs. After this
week's work that page's values are `bn254`, `bls12-381`, `ecdsa-secp256k1` and `ecdsa-p384` — two
curves beside two signature schemes — so "Signatures today" misdescribes half of them. A pairing
curve used to verify a proof is not a signature. "Classical today" is the one wording true of every
value on that page, and it needs no data change.

**Alternatives considered:** leaving the mismatch, which asks the reader to know that `bn254` is a
curve and not a scheme; renaming the column site-wide, which would read oddly on the many pages whose
values really are signature schemes, and would touch every category page. The seat that found this also
suggested "Curve checked on Ethereum", which is wrong now that a TEE path's secp256k1 signature is
checked on Ethereum without being a curve check.

**Status:** Privacy protocols and Staking have the same mismatch less sharply and are left alone for
now; each can be added to the map when someone decides its wording. Raised by the rollup-proofs seat,
decided by the maintainer.

### D92 — A status is a shape and a word, never colour alone (2026-12-09)

- **Decision:** every status badge shows a shape and a word as well as a colour.
- **Decided by:** assistant default, accepted. First plan, D17.
- **Why:** a reader who cannot tell the colours apart must still read the status.

### D93 — "?" help as a native popover (2026-12-09)

- **Decision:** a "?" next to a term opens a one-sentence definition in a native HTML popover, on click, tap or Enter, and falls back to a link to the term's entry. No script is needed.
- **Decided by:** the maintainer asked for "?" help; the mechanism was an assistant default, accepted. First plan, D6.
- **Why:** it must work with the keyboard and without JavaScript.

### D94 — Author links as plain links (2026-12-09)

- **Decision:** the header or footer and the About page link the author's X and LinkedIn profiles as plain links, with no icon font and no embed.
- **Decided by:** the maintainer asked for the links; the form was an assistant default, accepted. First plan, D9.
- **Why:** an embed or an icon font would load content from another host ([D96](#d96--privacy-by-construction-2026-12-09)).
- **Status:** the GitHub profile joined them with [D42](#d42--the-footer-links-the-authors-github-profile-2026-12-11).

### D3 — A search page (2026-12-10)

- **Decision:** a search page in the main navigation. Without JavaScript it lists every entry with its link; the local script filters that list in place. No index file, no fetch, no form.
- **Decided by:** the maintainer asked for a search bar; the design was an assistant default, accepted. Plan D3.
- **Why:** the page must work without the script and without any request ([D2](#d2--one-small-local-script-2026-12-10)).

### D4 — Sortable tables (2026-12-10)

- **Decision:** the chains table loads in rank order and every other status table by name. The rank, name, layer and next-milestone headings sort the table, showing the order with an arrow and a word. Rows carry ids so links can land on a row.
- **Decided by:** the maintainer asked to order by market cap "with the possibility to order by name or any other field relevant"; the design was an assistant default, accepted. Plan D4.
- **Why:** the maintainer's request; the arrow and the word follow [D92](#d92--a-status-is-a-shape-and-a-word-never-colour-alone-2026-12-09).

### D6 — Links to other sites open in a new tab (2026-12-10)

- **Decision:** every link to another host opens in a new tab, with a visible "↗" and a hidden "(opens in a new tab)" for screen readers, and asks the browser to send no referrer.
- **Decided by:** assistant default from the maintainer's request, accepted. Plan D6.
- **Why:** the maintainer: "better if hypertext when clicked open a new tab".

### D14 — Plain layout, checked for colour blindness (2026-12-10)

- **Decision:** the plain layout stays. The status palette is checked in light and dark mode under deuteranopia, protanopia and tritanopia, keeping shape and word on every badge. Long intros become lists. Only readability fixes, each shown with a before and after screenshot.
- **Decided by:** assistant default from the maintainer's request, accepted. Plan D14.
- **Why:** the maintainer asked to keep the design sober and "suitable for daltonian too".
- **Alternatives considered:** a new visual identity (a non-goal of the plan).

### D20 — Logo and favicon (2026-12-10)

- **Decision:** the author's logo, resized once and committed, is the favicon and appears small beside the title in the header, linking to the author's blog.
- **Decided by:** the maintainer; the resizing tool and the placement were an assistant default, accepted. Plan D20.
- **Why:** the maintainer asked for the logo to be shown small.
- **Status:** the logo's link is superseded by [D186](#d186--the-header-logo-links-to-the-home-page-2026-12-15); the logo and favicon stay.

### D42 — The footer links the author's GitHub profile (2026-12-11)

- **Decision:** the footer and the About page link the author's GitHub profile, not the repository.
- **Decided by:** the maintainer. Plan D42.
- **Why:** the maintainer: "I would finally prefer to put the link toward my profile on github (and not the project)".
- **Status:** supersedes the footer link to the repository added the same day.

### D46 — Social links stay text, no logos (2026-12-11)

- **Decision:** the X, LinkedIn and GitHub links stay text links with the new-tab arrow. No brand logo was downloaded or used.
- **Decided by:** the maintainer, who first chose logos and then reversed it ("None: keep text links").
- **Why:** not recorded. The brand toolkits bind whoever downloads them to their terms, and LinkedIn's guidelines restrict how its logo is combined with words.
- **Alternatives considered:** logos in the footer, logo and text on About (chosen first).

### D55 — Diagrams as static SVG (2026-12-11)

- **Decision:** diagrams are written in PlantUML, rendered by hand to static SVG and committed; the build only copies them. Each has a caption, a text description and the references it restates, and is reviewed for its cryptography. Groups: algorithm structures, migration paths, chain-specific flows, and custody dependencies if relevant and readable.
- **Decided by:** the maintainer (the diagrams, the four groups, timing after version 3). Plan D55.
- **Why:** no JavaScript, no request to another host and an unchanged CSP. The switch from Mermaid to PlantUML: private reason, not recorded here.
- **Alternatives considered:** Mermaid (chosen first, the same day).

### D60 — Short paragraphs, everywhere (2026-12-11)

- **Decision:** one idea per paragraph, at most about three sentences or 60 words; parallel items become a lead sentence and bullets. A test fails on any paragraph of the built site over 80 words. Rewrapping changes no wording, citation or level.
- **Decided by:** the maintainer. Plan D60.
- **Why:** the maintainer asked for shorter paragraphs in the first feedback; only the bridges intro had been changed, so the maintainer repeated the request with the oracles intro as the example.

### D95 — An optional theme menu (2026-12-13)

- **Decision:** a theme menu with Auto, Light and Dark. Auto follows the system setting, as before, and stores nothing. Light or Dark is kept in the browser under the single key `pq-theme`; choosing Auto again deletes it. The Privacy page says so.
- **Decided by:** the maintainer ("1 but keep the automatically switching").
- **Why:** the maintainer asked for an optional dark mode, and a choice that is not remembered would reset on every page.
- **Alternatives considered:** not remembering the choice; keeping the automatic mode only.
- **Status:** narrows the no-storage rule of [D96](#d96--privacy-by-construction-2026-12-09) to this one key.

### D114 — "Show only" buttons above the Blockchains table (2026-12-13)

- **Decision:** the Blockchains page gets a row of "Show only" buttons above its table. They show one group of rows at a time: post-quantum accounts in production, privacy chains, layer 2s and Bitcoin layers, proof-of-work chains, and the chains in the market-cap top 10.
- Each group is computed at build time from data the page already shows, never kept as a separate list: the accounts level, the row's kind, the consensus cell, the rank column, and, for privacy chains, the chains that the Privacy protocols page links to.
- Abelian is added to the Privacy protocols page's chain links, since its row describes it as a privacy chain built on a lattice-based ring signature.
- `site.js` hides the other rows and keeps the chosen group only in the page address (`#show-privacy`), so a filtered view can be linked. It stores nothing; without the script the buttons stay hidden and every row shows. The Privacy page says so.
- A category lists the groups it offers in `filters`; the build rejects an unknown group.
- **Decided by:** the maintainer asked for a way to show only some kinds of chain, naming post-quantum chains in production and privacy chains. The other three groups and the rules for each are an assistant default.
- **Why:** with 51 rows, a reader looking for one kind of chain had to scan the whole table. Computing the groups from the shown data keeps a group from drifting away from the rows.
- **Alternatives considered:**
  - separate pages per group, which would duplicate rows;
  - a hand-kept `groups` field on each row, which can drift from the levels;
  - a "no plan found" group, left out for now.

### D144 — Gaps may hold bullets; long reference links wrap on phones (2026-12-14)

- **Decision:** a gap's text may be a list of paragraphs and bulleted lists, rendered like the category intros; the admin-keys gap is a lead sentence plus one bullet per example, with its words and citations unchanged.
- Items of a page's reference list wrap anywhere, so long file paths and contract addresses no longer push the bridges page sideways on a phone.
- **Decided by:** the maintainer for the bullets ("Bullets, in P3", plan D57); the wrapping rule is an assistant fix from the final check, under delegated authority.
- **Why:** the admin-keys gap had grown to four long sentences, against the short-paragraph rule; the final check found the bridges page 150 px wider than a 390 px screen.

### D147 — Short lines on long cells (2026-12-14)
- **Decision:** a layer cell whose visible text is over 25 words gets a `short` line of at most 20 visible words, shown in the table with a "more" link to the full text in the row's details.
- A short line adds no fact and no reference, holds no `[[…]]` marker, keeps the cell's key qualifier ("testnet", "opt-in", "proposed", "draft"), and every number and date in it occurs in the cell.
- `visible_words` in `pqsite/sitedata.py` counts the words; a long cell without a short line is a build warning, not an error.
- A short line does not change a row's `as_of`, so no `<lastmod>` moves.
- **Decided by:** the maintainer ("Do 2 if you think it is improved the website quality"); the word limits, the warning and the `as_of` rule are assistant defaults the maintainer accepted (plan #69 D2–D4, D30, D42, D44).
- **Why:** long cells made the tables hard to scan; the full text stays one click away.
- **Status:** for the Blockchains Accounts and Consensus cells, the threshold is superseded on 2026-12-28 by [D455](#d455--every-blockchains-accounts-and-consensus-cell-carries-a-short-line-2026-12-28): every such cell carries a short line.

### D148 — Level summary and four colour bands (2026-12-14)
- **Decision:** each category page with layers shows, under its intro, one line per layer counting the rows at each level, with shape and word.
- The nine levels share four colour bands: in use, testing, planned or research, no plan. Shape, word and border still tell the levels apart; text contrast stays at 4.5:1 or more in both themes.
- The light-mode planned band moved to a blue-violet so that it and the in-use band pass the tritanopia check; the About page calls it blue-violet.
- **Decided by:** assistant defaults from the readability review, accepted by the maintainer (plan #69 D5, D6, D43); the tritan fix by the maintainer ("Both", after the review).
- **Why:** nine colours were too many to tell apart, and the summary gives the picture before the table.

### D149 — Phone cards, a filter box and links back to the table (2026-12-14)
- **Decision:** under 40rem a status table shows each row as a card, CSS only, each value labelled with its column heading.
- A "Filter rows" box above every status table hides rows whose visible text lacks a typed word, works with "Show only", announces "N of M rows" and stores nothing; it is absent without the script.
- Each details section ends with "Back to the table", and the rank column is headed "Rank".
- **Decided by:** assistant defaults accepted by the maintainer (plan #69 D7, D8, D10, D12, D41).
- **Why:** wide tables scrolled sideways on phones, and long pages needed a way back and a way to narrow the rows.

### D150 — No sticky table header (2026-12-14)
- **Decision:** the dead `position: sticky` rule on table headings is removed; no nested vertical scroll box is added.
- **Decided by:** the maintainer accepted the outcome of the check (plan #69 D11, "Both" in the second pick).
- **Why:** the heading cannot stick inside `.table-scroll`, which scrolls sideways; the summary line and the "Back to the table" links cover navigation.

### D151 — Size charts on the Algorithms page (2026-12-14)
- **Decision:** the Algorithms page gains three charts built at build time from the size tables: signature sizes, signature public keys and encapsulation keys.
- Each is HTML rows with one inline SVG bar, patterns defined once per page, no style attribute and no script, so the CSP is unchanged. They differ from the hand-drawn diagrams of D55, which the build only copies.
- The public-key chart notes that the two ECDSA keys use different encodings (secp256k1 at 33 B compressed, P-256 at 64 B raw), after the cryptography review.
- **Decided by:** assistant defaults accepted by the maintainer (plan #69 D51–D54); the encoding note from the cryptography review, applied in full by the maintainer's pick.
- **Why:** sizes are easier to compare as bars than as numbers.

### D152 — Readability items left out (2026-12-14)
- **Decision:** not done from the readability review: a "For holders" column, "?" on first occurrence only, a collapsible how-to-read, a jargon rewrite, and status filter buttons.
- **Decided by:** the maintainer (plan #69 D13).
- **Why:** a holder column would be advice (D27); the others were left for later.

### D162 — Wide tables reachable by keyboard; an accessibility scan before publishing (2026-12-15)
- **Decision:** every `.table-scroll` wrapper is a named region (`role="region"`, an `aria-label` naming its table) with `tabindex="0"` and a visible focus outline, so a keyboard user can reach and scroll a wide table on a phone. A test checks every wrapper on every built page.
- The built pages are scanned with axe-core (WCAG 2.0, 2.1 and 2.2 A and AA rules, plus best practices) at 390 and 1280 px, in light and dark, before publishing. Each finding is fixed when it is relevant and feasible, or the reason it is not is recorded here.
- First scan (15 Dec 2026, 63 pages): one violation, `scrollable-region-focusable` on 21 pages at 390 px, fixed by this entry.
- Two needs-review rules are left as they are:
  - `color-contrast`: the shape symbols of the level badges, which are hidden from screen readers, and cells whose background axe could not determine; the text was measured at 4.5:1 or more in plan #69's validation;
  - `label-content-name-mismatch`: the "?" help buttons, named "What is …?"; the visible "?" is a symbol, and the name states its purpose.
- **Decided by:** the maintainer asked for the scan and for relevant, feasible findings to be applied (2026-12-15); the fix and the two leave-outs are assistant defaults for the maintainer to review.
- **Why:** reaching scrolling content by keyboard is WCAG 2.1.1 (Keyboard); a scan of every page catches such issues before readers meet them.

### D179 — A Categories menu, a breadcrumb and a grouped home page (2026-12-15)

- **Decision:** the header gets a "Categories" menu listing the 19 categories under five sections; it is a `<details>` element and needs no script.
  - Category pages get a breadcrumb (Status › section › category) and an "In this section" line.
  - The home table is grouped by the same five sections.
  - The menu, breadcrumb and siblings use the short category names, as the existing nav does.
- **Why:** the header listed the 19 categories in one flat row, with no grouping anywhere.
- **Alternatives considered:** five labelled rows, always open; the home page and a breadcrumb only.
- **Decided by:** the maintainer (the menu, the five sections); the breadcrumb target and the short names were assistant defaults the maintainer accepted. Plan #72 D6–D8.

### D180 — Charts made by the build (2026-12-15)

- **Decision:** charts are inline SVG written by the build: the numbers are always in the text, the SVG is hidden from screen readers, and each level has a pattern as well as a colour.
  - The home page has one bar per category; each category page an overview of its layers; the timeline a count of events per month from January 2025; the Algorithms page the standards strip (D176).
  - The Blockchains overview lists the ten best-ranked chains, with a line saying market rank says nothing about post-quantum readiness.
  - The overview says a TLS transport layer is "not counted in the level"; the existing legends keep "not counted in the row's summary". The two say the same rule in two places, and the legends' text is pinned by tests (D163).
- **Why:** the maintainer asked for graphs where they make a page easier to read; the plan allows no new script file and no chart library.
- **Decided by:** the maintainer (which graphs); the chart module and its rules were assistant defaults the maintainer accepted; the two wordings kept by the assistant under delegated authority. Plan #72 D9–D13, D20, D22.

### D181 — A forgiving row filter (2026-12-15)

- **Decision:** the row filter ignores case, accents and punctuation inside a word, so "mldsa", "ML DSA" and "ml-dsa" find the rows naming ML-DSA. The page and the script fold the text the same way.
- **Why:** the filter did not find "mldsa" for "ML-DSA".
- **Alternatives considered:** folding plus more text searched; fuzzy matching.
- **Decided by:** the maintainer. Plan #72 D14.

### D186 — The header logo links to the home page (2026-12-15)

- **Decision:** the logo in the header links to the site's home page, in the same tab, instead of the author's blog.
  - The site title beside it already links home, so the logo link is hidden from screen readers and left out of the keyboard order: those readers meet one home link, not two.
  - The About page still credits the logo to the author's blog, with a link.
- **Decided by:** the maintainer; hiding the duplicate link was an assistant default.
- **Why:** the maintainer: clicking the logo "should send to the website home page", not to the personal website.
- **Status:** supersedes the logo link of [D20](#d20--logo-and-favicon-2026-12-10).

### D192 — The standards strip keeps short date labels, and this is why (2026-12-17)

- **Decision:** the dated strip of standards on the Algorithms page shows "May 2018" and "2030" rather than the site's full date format; every other date on the site keeps that format. The exception is named in the test by page, so a second page cannot take it up quietly.
- **Why:** the behaviour was already shipped and `pqsite/render/base.py` attributed it to D176, which records the strip's content and its build rules but makes no format choice at all. A rule enforced in code and absent from the log is a rule nobody agreed to. The reason it deserves to stay is the strip itself: its items sit in one dense row where a full date crowds the label, and its target items (IR 8547's 2030 and 2035) are years with no day, which a day-bearing format cannot show honestly.
- **Alternatives considered:** dropping the carve-out and deleting `charts._shown_date`, which would put a full date on items that have only a year; and leaving the code's citation as it stood, rejected because it pointed at a decision that does not say it.
- **Decided by:** found by the seat writing the one-format test (plan #73, T20); an assistant default, awaiting the maintainer's confirmation.

### D196 — The category one-liner is written, not derived (2026-12-17)

- **Decision:** each category's one-line description under the header is a hand-written `nav_line` in the data, checked by the build, rather than a sentence the build takes from the category's intro or its `short`.
- **Why:** D62 specified the derived form. What shipped is the written form with its own build check, which reads better than a truncated intro and cannot silently change when an intro is edited. Recording it so the difference does not look like drift from D62.
- **Status:** supersedes the derivation half of D62; the rest of D62 stands.
- **Decided by:** built this way in plan #73 and reported by the seat writing the header tests (T20); an assistant default, awaiting the maintainer's confirmation.

### D198 — Adjacent reference markers are separated to meet the 24 px target rule (2026-12-17)

- **Decision:** `.ref + .ref` carries a left margin, so two reference markers in a row have more than 24 px between their centres. The markers keep their size; they meet WCAG 2.2 AA 2.5.8 through the rule's spacing exception rather than by growing to 24 px.
- **Why:** the validator found `target-size` violations (serious) on the Node upgrades and Quantum pages in all four views: adjacent markers about 19.4 by 14 px with 14.8 px of safe clickable space. It built the plan's base commit and scanned the same pages there to establish that this plan introduced the fault, which it did by putting Sources markers in the open where other pages keep them inside closed row folds.
  - **The fix is a stylesheet rule and so covers every page, not the two that were measured.** The Blockchains page has 49 adjacent pairs inside closed folds that axe cannot measure; fixing only the measured pages would have corrected the measurement and left the fault.
- **Alternatives considered:** growing each marker to 24 by 24 px, rejected because superscript citations would then overlap neighbouring lines and could intersect each other, trading one target-size fault for another; and spacing only the two reported pages, rejected for the reason above.
- **The number is 0.45rem, not 0.35rem, and it was measured rather than chosen.** With every fold opened the validator measured the closest same-line centre-to-centre distance on each page: 30.1 px on Blockchains over 169 pairs, 25.0 px on Node upgrades, 28.8 px on Quantum. But three pages it had not scanned - Software KMS, Hardware wallets and Enclaves - hold 12 pairs at 23.0 px in their "PQ schemes" cells, where the marker renders at 17.4 px instead of 19.4 px, so 0.35rem fell 1 px short of the exception it exists to satisfy. 0.45rem clears every page measured.
- **Why that 1 px was worth a change** even though axe reports no violation on those three pages, most likely because markers follow text there and the rule's inline exception applies: the margin is the whole justification for leaving the markers under 24 px, so a page where it does not reach 24 px is a page where the reasoning does not hold. A rule kept for a reason has to meet that reason everywhere.
- **Decided by:** found by the validator in plan #73 (finding V1-1); an assistant default, awaiting the maintainer's confirmation.

### D200 — A robots.txt is shipped, even though crawlers read it only at a host's root (2026-12-17)

- **Decision:** `docs/robots.txt` ships with the site and names the sitemap. It is written by the build, like the sitemap, and appears in the output checks.
- **Why:** the maintainer asked for one anyway, knowing it is not read where the site is served from. It costs nothing, it is correct if the site ever moves to its own host, and a reader who looks for one finds the sitemap named.
- **Status:** supersedes the "no `robots.txt` is shipped" line of [D115](#d115--a-sitemap-for-search-engines-written-by-the-build-2026-12-13); the rest of D115 stands.
- **Decided by:** the maintainer, 2026-12-16 ("Create however a robots.txt even if it is not read at the root").

### D201 — The Quantum page is no longer "tables only" (2026-12-17)

- **Decision:** the Quantum computers page may use another structure where it reads better: a chart with its table beside it, a milestones box, a physical-model column, cards on a phone. Every number stays cited, and a structure chosen instead of a table is stated in the task report and walked by the validator.
- **Why:** the maintainer asked for the "tables only" rule to be lifted where another structure serves the reader better. The page now carries two figure-and-table pairs, where the figure shows the shape and the table carries the dates and the citations.
- **Status:** supersedes the "tables only" words of [D34](#d34--a-quantum-computers-page-2026-12-11); the rest of D34 stands.
- **Decided by:** the maintainer, Q23 ("Remove the table only rule to propose other structure if it is best in terms of user experience").

### D204 — The filter box's layout shift is not fixed in plan #73, and why (2026-12-17)

- **Decision:** the layout shift caused by the filter box is left for plan #74, recorded rather than patched.
- **What it is:** `site.js` builds the "Filter" box and inserts it above the list, so the list moves down when the script runs. The validator measured a mobile layout shift of 0.206 on Node upgrades in one run and 0.202 on Glossary in another, with the other page at 0 each time: **one fault on every page with that box, landing on whichever page a run catches at the wrong moment.** It affects the status tables' box too, not only the two pages measured.
- **Why it is not fixed here:** every clean fix touches a stated principle or a guess. Reserving the space needs the box, or an empty slot, in the built HTML, and the site's rule is that the box is absent without the script and the page is complete without it. Sizing a reserved space by hand cannot match a box whose hint sentence wraps to a different number of lines on each width, so it would trade a shift for a gap. Running the script before first paint would mean a blocking script, against the page-weight and policy choices already recorded.
- **The cheapest route, found by the validator after this entry was written:** the only indeterminate part of the box is the hint paragraph, which wraps from one line on a wide screen to three on a phone. It is already the input's `aria-describedby` target, so hiding it visually keeps it for assistive technology and leaves a label-and-input height that is deterministic - a reservation the script cancels, with no box in the built HTML, no blocking script and no guessed height. That makes this a content call, whether sighted readers keep a visible hint, rather than a change to the principle that the page is complete without the script. **It is still the maintainer's call, so the deferral stands**, but it is a smaller question than the three below.
- **What plan #74 should decide:** whether the filter box may be built into the HTML and merely wired by the script, which removes the shift and keeps the page working without the script, at the cost of a box that does nothing when the script is absent. That is a change to a principle, so it is the maintainer's call, not a fix to be slipped in at a plan's close.
- **Decided by:** found by the validator in plan #73 (finding V1-2, corrected by it from a single-page fault to a general one); the deferral is an assistant default, awaiting the maintainer's confirmation.
- **Status — re-measured on the maintainer's ruling of 18 December, and the deferral still stands.** The figure here was one sample, so it was characterised properly: **126 loads** in two tools. The result corrects one sentence above and strengthens the rest.
- **The shift is the page, not the measurement.** Its size is fixed, not noisy: every load that shifts at all shifts by the same amount — **0.059** at 390 x 844 in 59 of 60 browser loads, and **0.0735** in 4 of 6 page-quality runs. What varies is whether it happens, not how much. Under a throttled processor, which is what a phone has, it happened **every time**: 20 of 20 at four times slower and 20 of 20 at six times. The runs that score zero are a fast machine winning a race, not the fault being absent.
- **What moves, exactly:** the script inserts a 142 px filter box above the list, and the Glossary's definition list drops from 553 px down the page to 707 px.
- **One sentence above is wrong, and this is the correction.** It is not "landing on whichever page a run catches at the wrong moment". It lands on the **Glossary every time and on Node upgrades never** — 0 of 60 loads there, at every processor speed — and the reason is structural rather than random: this measure counts only what moves **inside the first screen**. The Glossary's list begins at 553 px, inside the 844 px screen, so its move is counted; Node upgrades' list begins at **1,040 px**, below the fold, so its identical 158 px move is counted as nothing. Both pages carry the same box and the same fault.
- **So the fault is general, as the finding said, and the score is not.** A page with that box below the fold hides it from the measure entirely, which is why a number from one page cannot speak for another.
- **What plan #74 changed about the question.** The last point above asks whether the box may be built into the HTML and merely wired by the script, "at the cost of a box that does nothing when the script is absent". That cost no longer has to be paid: [D212](#d212--the-phone-menu-is-a-drawer-one-item-a-row-every-row-44-px-2026-12-17) renders the theme control in the page and shows it only on a page the script has marked before the first paint, so with no script it is **never drawn** rather than drawn and inert. The same shape fits the filter box, and it removed that page's shift to **0.000**. The question is therefore smaller than it was: not whether to accept a dead control, but whether to use a pattern the site already ships.
- **Not fixed here.** The maintainer's ruling was to measure, so the box is untouched.


### D205 — Zcash's accounts level is "live", not "partly live", because no use is cited (2026-12-17)

- **Decision:** the Zcash accounts cell moves from `partly-live` to `live`, and the cell says why: no Bonsai-signed or version 7 transaction has been found on Mainnet (searched 2026-12-17).
- **Why:** [D80](#d80--partial-split-into-partly-live-and-testing-2026-12-13) defines "Partly live" as **in real use on mainnet or in a shipped product, but limited**, and the legend repeats it. A search of all the site's data found no source showing one Bonsai-signed transparent transaction or any version 7 transaction. "Live (announced)" is defined as *available now by the provider's own statement or code; no real use found yet*, which is exactly the state: Zcash's own announcement says the upgrade activated, and no use is cited. The level was asserting use that nothing on the site shows.
- **What does not carry it:** the Ironwood recoverable pool, which the row names first, has existed since NU6.3 in July while the level stood at `testing`, and the row's own detail calls it a safety net rather than post-quantum security.
- **Why this is not a promotion in substance:** the two levels differ on the axis of *use*, not of strength, and `live` states openly that no use was found. The limitation a reader needs - transparent addresses only, shielded pools unchanged - is in the cell either way.
- **What would move it to "partly live":** one Bonsai-signed or version 7 transaction on Mainnet, cited and dated. That is observable and dateable exactly as the activation height is, under [D199](#d199--a-height-fixed-by-a-specification-plus-a-dated-reading-of-the-chain-satisfies-m4-2026-12-17).
- **Decided by:** found by the validator in plan #73, which read the level definitions against the site's own data rather than against the upgrade's importance; an assistant default, awaiting the maintainer's confirmation.

### D206 — A ZIP reader is a third-party source, whatever it reproduces (2026-12-17)

- **Decision:** `zipreader.org` is cited with `kind: third-party`, not `official`. Zcash's own pages are `zips.z.cash` and the project's own channels, and every other ZIP reference on the site uses them.
- **Why:** the References page defines `official` as the organisation's own blog, documentation, security page or press release, and states that a status rests on primary sources while third-party analyses are leads that never carry a status alone. A site that faithfully reproduces someone else's specifications is still not that organisation speaking, and the label is what a reader uses to judge the claim.
- **What this does not change:** the Zcash activation does not rest on it. The project's own announcement and the dated chain reading carry it, and this reference only confirms the two heights and that the post-quantum ZIPs are still drafts.
- **Decided by:** found by the validator in plan #73 (finding V1-12), on a reference added earlier the same day by the assistant; an assistant default, awaiting the maintainer's confirmation.

### D207 — The header's section panels are popovers, not folds (2026-12-17)

- **Decision:** each section tab is a button that opens its panel as a native popover, so the panel floats over the page in the browser's top layer. The tab loses its leading triangle and gains a chevron after the label, drawn in CSS; the panel is a card with its own background, a soft shadow and rounded corners; its links lose their underline, which returns on hover and on focus; the tab of the section the reader is in carries a 3 px bar in the accent colour, from `aria-current`.
- **Why:** a `<details>` element expands **in the document flow**, so opening a panel pushed the page down. Measured on the built site before the change, at 1280 px in Chromium: opening a tab moved `<main>` down by 105 to 258 px, depending on how many rows the panel holds. Measured after it, in Chromium 156, Firefox 162 and WebKit 27.2 at 390 and 1280 px: 0 px, for all seven tabs, on the home page and on a category page.
- **Why no library:** the popover is already in this site, for the "?" help of [D93](#d93---help-as-a-native-popover-2026-12-09). The browser gives Escape, the click outside, one panel open at a time, the `aria-expanded` state and the focus returning to the tab, so four behaviours written by hand in `site.js` were deleted rather than kept beside the primitive.
- **What the stylesheet had to say out loud:** a popover's invoker is its implicit anchor, but `position-anchor: auto` must be written out. With it left to its initial value, all three engines placed the card at a corner of the window instead of under its tab.
- **Where popover is unsupported:** the attribute is ignored, so the tabs are hidden and the panels read as lists in the flow, each naming its own section. That is the shape the "?" help already falls back to.
- **Alternatives considered:** a menu library (Floating UI, accessible-menu, a11y-dialog), declined in plan #74 as a dependency bought for a defect the primitive already answers; and keeping `<details>` with an absolutely positioned panel, which stops the page moving but leaves Escape, the click outside and one-at-a-time as hand-written script.
- **Status:** answers the layout shift [D150](#d150--no-sticky-table-header-2026-12-14) lived with. The header still scrolls with the page, and D150 stands on its own reasons.
- **What the chevrons cost, and what it changed about a rule that already passed:** the seven items plus the chevrons wrapped the bar to two rows at 1280 px and took the header from 103 px to 145 px, so the space between the tabs was spent instead — the gap between items, the tabs' own padding, and the space before each chevron. The header came back to 111 px and the tabs to 30 px.
  - Each tab therefore clears the 24 px target rule of [D198](#d198--adjacent-reference-markers-are-separated-to-meet-the-24-px-target-rule-2026-12-17) **by its own size**, where before it cleared it partly through the space around it. The rule still passes, for a different reason.
  - Anyone restoring that spacing later should know the size is now load-bearing: a smaller tab with generous gaps was acceptable before and is not now.
- **Decided by:** the maintainer, whose feedback was that the tabs read badly and that opening one moved the page; the popover as the means, the drawn chevron and the unsupported-popover fallback are assistant defaults, awaiting the maintainer's confirmation. Plan #74, D-74-9 and D-74-12.

### D208 — The accent is deep teal, and blue is left to the charts (2026-12-17)

- **Decision:** `--link` becomes `#0d6666` in the light theme and `#69cbcb` in the dark one, in place of `#0b57d0` and `#8ab4ff`. `--chart-post-quantum` keeps the two blues it had.
- **Why the accent moves at all:** the maintainer read the shipped layout and found the blue ugly. Everything interactive on the site reads this one variable, in bold or underlined, so every page read as a wall of default browser links.
- **Why blue in particular had to go:** `--chart-post-quantum` was the same hex as `--link` in both themes, so blue meant "interactive" and "post-quantum data" at once. Leaving the chart colour where it is and moving the accent separates the two meanings, which is a correctness gain and not only a matter of taste.
- **Measured, not assumed:** 6.75:1 on the light background and 6.19:1 on the light panel; 9.40:1 and 8.35:1 on the dark pair. WCAG 2.2 AA asks 4.5:1 for text. Against the four status-band backgrounds the accent stands at least 47 CIE76 delta E in every one of normal vision, deuteranopia, protanopia and tritanopia, so it never reads as a status.
- **Why this exact hex, and not the lighter `#0f6e6e` the plan opened with:** links are also drawn on the green `--band-in-use-bg`, which `.references li:target` paints behind a reference the reader has just jumped to. **That is a surface where the change first made things worse: `#0f6e6e` reads 4.37:1 there, under AA, where the old blue read 4.62:1 and passed.** The dark theme was already failing on the same surface before anyone touched it, at 4.36:1. The deeper pair reads 4.88:1 and 4.77:1, so it closes a failure the accent introduced in the light theme and one that predates it in the dark. No other ratio is lowered; every one is raised.
- **What the measurement also showed:** the teal and the muted grey are 4.3 delta E apart under deuteranopia in the light theme, and 8.1 in the dark, so a link and the muted text around it look the same colour to a red-green colour-blind reader. Prose links keep the browser's underline, which is what tells them apart; a future change that removes that underline would break it.
- **Alternatives considered:** keeping the blue and changing only the weights and underlines, which leaves the two meanings of blue joined; moving `--chart-post-quantum` instead, which would re-open the chart palette and its own measurements; and keeping `#0f6e6e` and accepting the `:target` failure, which was rejected because a measured AA failure outranks a hex that nobody had reasoned about.
- **Decided by:** the move off blue is the maintainer's feedback of 17 December. The choice of deep teal is an assistant default from plan #74; the exact hex was deepened after the `:target` measurement, awaiting the maintainer's confirmation.
- **Status: superseded on 2026-12-18** by [D227](#d227--the-accent-is-blue-again-and-a-non-colour-cue-is-what-keeps-it-safe-2026-12-18), which took the accent back to blue and keeps it safe with a cue that is not its colour. The site has not been teal since.

### D209 — The reference markers read the muted grey (2026-12-17)

- **Decision:** `.ref a` sets `color: var(--muted)` and gains an underline on hover and on focus. The markers kept no colour of their own before, so all 4,454 of them inherited the accent.
- **Why:** the markers are the densest interactive thing on the site, and in the accent colour they pulled the eye away from the prose they annotate. The maintainer's feedback named them; it put their number at roughly 770, and the built site carries 4,454.
- **Why this does not weaken WCAG 1.4.1:** colour never distinguished a marker in the first place. In the accent a marker stood 2.58:1 from the body text it sits in, under the 3:1 that WCAG technique G183 asks of a link set apart by colour alone, so the bracket notation `[n]` and the superscript position have always been what identify it. In grey a marker stands 2.65:1 from the same text, marginally further, and the new hover and focus underline adds a cue the markers did not have.
- **Checked:** axe-core 4.14.1 over all 65 pages at 390 and 1280 px in both schemes, 260 runs, 0 violations, and no marker in any needs-review item; Lighthouse accessibility 100 on the five pages plan #73 measured, mobile and desktop.
- **One surface left open, measured:** `.entry li:target` paints `--band-testing-bg` behind an entry the reader has just reached from a "more" link. On the dark theme's band, `--muted` reads 4.32:1, under AA, where the accent read 4.95:1, so the markers lose on that one transient surface what they gain everywhere else. The shortfall is not the markers': every piece of muted text in a targeted entry has read 4.32:1 there since before this plan. Fixing it means lightening the dark `--muted` itself, which is a site-wide variable with its own measured history, so it is recorded here rather than changed in passing. Lightening it to `#a8aeb8` would read 4.63:1 on that band and raise every other muted ratio.
- **Alternatives considered:** a permanent underline on every marker, which at 0.75em crowds the superscript against the line above; and leaving the markers on the accent, which is what made the pages read as a wall of links.
- **Decided by:** the maintainer's feedback of 17 December, carried into plan #74; the grey and the hover underline are an assistant default, awaiting the maintainer's confirmation.
- **Status:** the accent this entry was written against was replaced on 2026-12-18 by [D227](#d227--the-accent-is-blue-again-and-a-non-colour-cue-is-what-keeps-it-safe-2026-12-18). The grey markers themselves stand and are still what the site ships.

### D210 — The legend is the key to the charts: each level carries its texture (2026-12-17)

- **Decision:** in the page legend, every level shows the texture its chart bars are drawn with, beside the shape and the word it already had. One legend keys the table and every chart on the page; a chart gets no legend of its own.
- **How it is held:** the bars and the key are drawn from one set of tiles, so they cannot show a level differently. The build fails when a page draws a level in a chart that its legend does not key.
- **Why:** [D92](#d92--a-status-is-a-shape-and-a-word-never-colour-alone-2026-12-09) gave every level a pattern so that colour is never the only cue, but nothing on the site said which texture meant which level. The textures therefore told a bar's segments apart without naming any of them, which is not what D92 asked for.
- **What was not lost:** each bar is followed by a line naming every level and its count, in the same order as the segments. Nothing said so, so a reader looking at the diagram could not read it.
- **Scope:** 20 pages draw a level, not the home page alone.
- **Alternatives considered:** a key beside each chart, which repeats the vocabulary on every page that has one and lets the two copies drift; a key on the home page only, which leaves the 19 category pages unreadable.
- **What is deliberately not keyed:** the single-colour bar, which counts rather than grades and names no level; and "not recorded", which is the absence of a level and is not in the legend. A chart that ever draws "not recorded" fails the build until it is keyed or kept out, which is the point.
- **The key stays in the open:** on a page that draws bars, the build also fails when the swatches sit inside a closed `<details>`, a popover or an element marked hidden. A key a reader must open first is in the markup and not on the page, which is the one shape that satisfies a check and still leaves the textures naming nothing. What a stylesheet hides is not claimed: a check on the built HTML cannot see it.
- **A texture counts as a key only beside its level's word:** a swatch standing alone names nothing, so the build counts it only when the level's word is in the element that holds it. This is what tells the key from a control that wears the same texture, such as a filter chip. It is a local test, not a search of the page, because a word anywhere on a page says nothing about a texture elsewhere on it.
- **Decided by:** the gap was reported by the maintainer on 17 December; the placement is plan #74's D-74-3, an assistant default, awaiting the maintainer's confirmation. The two rules above were asked for by the orchestrator of plan #74, against a legend rework that may fold the block away or turn the repeated level counts into filter chips.
- **Status: the scope narrows in v0.5.0, and the rule does not.** [D394](#d394--the-home-pages-stacked-chart-becomes-a-wall-of-one-square-per-entry-2026-12-25) removes the home page's chart, so the pages that draw a textured bar stop including it. Every rule and build check above stands unchanged for the pages that still draw one. Applied on 27 December 2026 in the change that applies the v0.5.0 design: the home page no longer draws a textured bar, and the category pages, which still do, keep the legend as their key.

### D211 — The home page carries the legend (2026-12-17)

- **Decision:** the overview page shows the same legend as a category page, above its chart. The sentence "Levels can be hard to tell apart" leaves the paragraph above, since the legend already carries that link.
- **Why:** of the 20 pages that draw a level, the home page was the only one with no legend at all, and its chart is the one that shows all nine. Under [D210](#d210--the-legend-is-the-key-to-the-charts-each-level-carries-its-texture-2026-12-17) the key lives in the legend, so the page cannot key its chart without one.
- **Alternatives considered:** a key of its own above the home chart, which is the second vocabulary D210 rejects; the texture inside every status badge, which would put it in the nine columns of every table on the site.
- **Decided by:** plan #74's D-74-2, where the maintainer scoped the home page to cheap fixes and named the chart legend among them; the placement above the chart is an assistant default, awaiting the maintainer's confirmation.
- **Status: the mechanism changes in v0.5.0.** [D394](#d394--the-home-pages-stacked-chart-becomes-a-wall-of-one-square-per-entry-2026-12-25) replaces the home page's chart with a wall of squares, so there is no chart for a legend to sit above. The page still carries a key to all nine levels, as the "What each level means" list, which is what this decision asked for. Applied on 27 December 2026 in the change that applies the v0.5.0 design.

### D212 — The phone menu is a drawer, one item a row, every row 44 px (2026-12-17)

- **Decision:** below the phone breakpoint the header's menu is a drawer that covers the page, opened by the "Menu" button and held in a native popover. One item a row, full width, and every row a reader taps at least 44 px tall. Search is the drawer's first row and the theme menu its last, rendered in the page rather than built by the script; the groups stay disclosures, each keeping the one-line description it already shows under every link.
- **What it replaces:** the `<details>` fold that plan #73 shipped under its own D61, recorded here in [D202](#d202--what-plan-73-shipped-2026-12-17) as "a Menu control on a phone". That fold expanded inside the page, so opening the menu pushed the page down, and the bar's own flex rules still applied inside it: the eleven items wrapped across four lines like a sentence rather than listing.
- **What was measured, before:** at 390 x 844 with the menu open, the rows were **22 px** tall and 49 to 236 px wide; the bar's own links (Status, Guidance, Timeline, Search) were **16 px**, a group's row 22 px and a link inside a panel 24 px. **Nothing reached 44 px**, and Search was the eleventh of eleven items.
- **What was measured, after:** every row is **390 px wide**; the links are **44 px** tall, a group's row 48 px, the "Menu" button 75 x 44, Search 314 x 44, Close 68 x 44 and the theme menu's control 128 x 44. The drawer fills the viewport, and the page's main content sits at the same offset before and after the drawer opens, so nothing underneath moves.
- **Why a popover and not a script:** it is the primitive [D93](#d93---help-as-a-native-popover-2026-12-09) already brought into this site for the "?" help, so Escape, the click outside and the focus returning to the "Menu" button are the browser's work and not the site's. Where a browser does not have the API the attribute is inert, the drawer is an ordinary block that is always shown and the whole bar reads as a list; the two buttons that would then do nothing are hidden rather than left to lie.
- **Why the drawer carries a Close button:** a drawer that fills the screen leaves no outside to tap. Without it a reader with no keyboard could leave the menu only by following a link.
- **Why Search leads it:** a reader who opens the menu to look something up should not scroll past every section first. The bar's own Search link stays last, where plan #73 put it when it rebuilt the header, and the stylesheet shows one of the two at each width. The second link costs one element a page and keeps the wide bar's order untouched.
- **Why the theme menu moved:** it sat in the brand line, where it took width from the site name and the subtitle. On a 390 px header that width is scarce, so it is now a row of the menu's own list.
- **It is a row of the menu at every width, and it took two measurements and a reversal to get there.** First it was taken off the wide bar as well, for height: eleven items already left only 22 px of spare at 1280, so a 180 px row wrapped the bar and the header grew from **103 px to 132 px** on every page. That removed the only way to override the system theme from a wide screen, which is where this site's long tables are read, and a reader comparing status bands is exactly the person who wants it. The height was the cheaper thing to give up, so the row came back.
- **The layout shift it used to bring, and why the row no longer brings it.** The script built the control and added it after the page was first drawn, so the bar gained a line and everything below moved once: **0.019** at the desktop profile against **0.000** on a control build where the switch is never mounted, which attributed the whole of it to that row. The control is now in the built HTML, laid out with the rest of the header, and `theme.js` only fills in which choice is current. Measured after: **0.000** on the home page and the Quantum computers page, mobile and desktop.
- **Why it is still not a control that does nothing without the script.** The stylesheet draws it only once `theme.js` has marked the page, and that script runs in `<head>` without `defer`, so the mark is there before the first paint and nothing moves. With JavaScript off the control is never drawn at all, rather than drawn and inert. That is what keeps [D204](#d204--the-filter-boxs-layout-shift-is-not-fixed-in-plan-73-and-why-2026-12-17)'s objection to a reserved control from applying here; **D204 stands alone and still needs its own ruling**.
- **Why not an inline script, which is the usual way to set such a mark:** this site forbids one twice over. The build refuses any `<script>` without `src`, and the policy is `script-src 'self'` with no `'unsafe-inline'` ([D2](#d2--one-small-local-script-2026-12-10)). The existing head script carries the mark instead, so no new file and no new policy.
- **What a reader on a wide screen would have lost, which is why this reversed:** the site follows the system's light or dark setting everywhere, and that is the default for everyone; what the hidden row removed was the ability to **override** it for this site. That is the control the maintainer asked for on 13 December, so losing it on a 29 px saving was the wrong trade. It is recorded here because it was the reason, not an afterthought.
- **The cost that expired on its own:** the 29 px was measured against a bar of eleven items. The header rebuild of the same plan leaves seven, with room for the row on one line, so the figure stops being charged once that bar lands. Until then the header is 132 px on a wide screen with JavaScript on, and 103 px without it.
- **Alternatives considered:** a text field in the menu instead of a Search link, declined because the search index lives on the Search page and a field would do nothing without JavaScript, which the plan did not ask for; a menu library for the drawer, declined by the plan's own D-74-12 after the proposal was checked against this codebase; keeping the theme menu in the brand line, declined because that is the width the plan set out to recover; and hiding the theme menu above the breakpoint, taken and then reversed, because 29 px of header height is not worth a reader of the wide tables losing the override.
- **Decided by:** the plan's phase-one task for the phone menu, from the design review of 17 December re-measured under D-74-4. The theme menu is in the menu on the maintainer's phone mockup of 17 December; its return to the wide bar is the orchestrator's design ruling, made after the maintainer handed the choice over on design grounds, and awaiting the maintainer's confirmation. The drawer's close button, the duplicate Search link and the 44 px figure are assistant defaults, awaiting the maintainer's confirmation. The review itself was prepared with Claude and is a proposal, not a source.

### D217 — One Categories tab, five columns (2026-12-17)

- **Decision:** the five section tabs of [D202](#d202--what-plan-73-shipped-2026-12-17) are one **Categories** tab. Its panel is a card of five columns, one per section, in the order the data lists them.
  - Each column is headed by its section's name and lists that section's categories, each with the one-line description the menu already gave it.
  - The bar is Status, Categories, Guidance, Timeline, Learn, About, Search: seven items where it held eleven.
  - The column headings carry the accent colour through its variable; the tabs' own words stay in the ordinary text colour.
- **Why:** the maintainer's mockup of a desktop mega menu, which puts all nineteen categories one click away instead of asking a reader to guess which of five sections holds the one they want.
- **Why it does not move the page:** the panel is the popover of [D207](#d207--the-headers-section-panels-are-popovers-not-folds-2026-12-17), so that entry's measurement holds for it — 0 px of movement below the bar, in three engines at 390 and 1280 px.
- **What this costs:** the bar no longer says which section the current page belongs to, only that the page is a category page. The accent bar under Categories carries that much; the breadcrumb and the "In this section" list carry the rest.
- **What this restores:** [D179](#d179--a-categories-menu-a-breadcrumb-and-a-grouped-home-page-2026-12-15) had one "Categories" menu over the same five sections. This is that shape again, with the sections side by side instead of stacked, and with a panel that overlays rather than expands.
- **Alternatives considered:** keeping the five tabs and widening their panels, which leaves the guessing in place; a two-level menu, which needs a second interaction before anything is readable.
- **Decided by:** the maintainer, in a mockup. The column order, the reserved heading ids and the wide card are assistant defaults, awaiting the maintainer's confirmation. Plan #74.

### D225 — On a phone a panel is part of the menu, not a card over it (2026-12-18)

- **Decision:** below the phone breakpoint the Categories, Learn and About panels are shown in the menu's own flow, each with its name above its rows, and the tabs that open them are hidden. Above the breakpoint they stay the cards of [D217](#d217--one-categories-tab-five-columns-2026-12-17).
  - The same markup serves both widths: the browser's rule that hides a closed panel is overridden here rather than a second copy of the links being written.
  - The menu scrolls, so no panel can run past the bottom of the window.
- **Why:** a panel opened over the menu that holds it is two layers to dismiss, and at 390 px it cost two faults measured in three browser engines — pressing Escape left the focus away from the control that had opened the panel, and in one engine the open card covered the next row, so that row could not be tapped. Neither is possible for a block in the flow: it cannot overlap the rows beside it, and one layer is left to close.
- **What it costs:** the menu is long — thirty-four links on one scroll, where tapping a tab would have shown one section at a time. The section names are what a reader scans instead.
- **Alternatives considered, all three measured or costed:** keeping each section a fold that opens in place, which is the shape [D212](#d212--the-phone-menu-is-a-drawer-one-item-a-row-every-row-44-px-2026-12-17) replaced; opening only the current section; and keeping the folds open above the breakpoint through a newer CSS property, which adds five stops to the keyboard path of every page and was declined for that.
- **Measured after the change:** every control in the menu at least 44 px tall, thirty-four links reachable, and Escape closing the menu and returning the focus to the button that opened it — in all three engines at 390 px.
- **What the tests can and cannot say about that 44 px, which the next person should not have to rediscover:** the test suite reads the stylesheet, so it can only say that a rule giving 44 px exists and matches every control the built page holds. It cannot say the control *is* 44 px, because a later rule may override the height and the asserted rule still exists and still matches.
  - A guard that matches nothing is caught by deleting the rule it names. A guard that reads a declaration a later rule overrides survives that test too, because the rule genuinely exists — so no mutation of the stylesheet exposes it.
  - **The browser measurement is therefore load-bearing, not a confirmation of the suite.** The rows that measured 30 px while this project's own check stayed green were found by measuring them in three engines, and only there.
- **Decided by:** the maintainer's plan asked for the panels not to move the page; the choice between the four shapes was an assistant default that the maintainer accepted. Plan #74.

### D218 — Four parts of the mega-menu mockup are not built (2026-12-17)

- **Decision:** the colour strip beside a category, the four-level legend under the panel, the single "data as of" date and the keyboard-shortcut badge are **not** built. The mockup is an illustration, and its author said its colours stand for nothing. Each of the four contradicts a decision this log already holds, and the measurement behind each is written here so a later reader does not re-propose it.
- **The colour strip:** four squares of about 12 px, with no number and no word. Plan #74's D-74-14 and D-74-15 require an entry count beside a bar for this reason, and [D14](#d14--plain-layout-checked-for-colour-blindness-2026-12-10) holds that nothing on the site may rest on colour alone. A proportional bar without a number also says nothing about how much data it stands for. If a strip is wanted later it carries a count and a word, and it is built from the category's own entries.
- **The legend:** the mockup teaches four levels; the site has nine, in four bands. The nine-level legend is where the levels and their textures are explained ([D210](#d210--the-legend-is-the-key-to-the-charts-each-level-carries-its-texture-2026-12-17), [D211](#d211--the-home-page-carries-the-legend-2026-12-17)), so a second and smaller scheme in the header would contradict the one the pages carry.
- **The date:** the mockup reads one date for all nineteen categories. The data holds six different `as_of` dates, from 2026-12-12 to 2026-12-17, so one date in the header would be wrong for most of them. If the header ever carries one it is the **oldest** and is worded as the oldest, never the newest; until then the honest place for it stays each page's own `as_of`.
- **The shortcut badge:** it shows a Mac modifier glyph, which is wrong for most visitors, and the shortcut it advertises does not exist. The header keeps a Search **link** and not a search field: a field there would need the script to reach the search page, and [D2](#d2--one-small-local-script-2026-12-10) holds that every page works without it.
- **Node upgrades, in passing:** it sits in the Networks column after Blockchains, where [D203](#d203--the-node-upgrades-page-groups-by-chain-and-a-scheduled-step-can-lead-it-2026-12-17)'s page put it, and it is a page and not a category. No column in the panel states how many items it holds, so nothing there can state a count that is wrong. If a count is ever added it counts categories and says so.
- **Decided by:** the maintainer, who measured the mockup against the data and the log before passing it on.
- **Why:** each of the four would put a claim on the page that the data does not support.

### D223 — The Standards dates strip is a chart with an axis, and no mark is ever hidden (2026-12-18)

- **Decision:** the dated strip on the Algorithms page keeps its drawing and gains what makes a drawing readable: a year axis with labelled ticks, a labelled line at today, a number on every mark that is the number of its milestone in the list, and a row below for any mark that would land too close to its neighbour.
  - **Nothing silently overlaps.** Two marks of one row keep 14 px between their centres, measured at the narrowest width the site is checked at. A mark that cannot keep that distance takes the next row down, keeping its true position; rows are reused as soon as there is room, so the strip grows only where it is crowded.
  - **The key stays in the figure's words.** What a numbered mark, an outlined mark and the today line mean is said in the caption, not in a new box of symbols beside the chart. [D210](#d210--the-legend-is-the-key-to-the-charts-each-level-carries-its-texture-2026-12-17) put the key to the charts in the one legend the page already has; a second legend here would be a second vocabulary for a reader to learn.
  - **This was tested against D210, not assumed to pass it.** The Algorithms page carries no legend, so D210's own home for a key does not exist here, and the question was put to the orchestrator rather than settled quietly. The ruling: D210 refuses a second vocabulary beside a chart, not an explanation of what a chart shows. A test asserts the figure grows no element of class `legend`.
  - **The caption names only what was drawn.** A strip with nothing planned does not promise an outline, and one whose dates are all behind us does not promise a today line. Words for a mark that is not there would be the same quiet overstatement as a `lastmod` for a row nobody re-read ([D220](#d220--a-references-date-is-not-evidence-that-a-row-was-re-checked-2026-12-17)), in the other direction.
  - **The strip is no longer stretched.** It has no `viewBox`, so its units are CSS pixels: a mark is 8×10 px and a year label keeps its shape at 390 px as at 1440 px. The SVG sets its own height from the number of rows it needs.
  - **A year label gives way to the "today" label** when the two would be written in one place, and the today line is not drawn at all when today falls outside the dates shown, where it would read as a milestone.
- **Why:** the strip drew nine marks for ten milestones. The HAWK withdrawal (29 Jul 2026) and RFC 10024 (Aug 2026) are eight days apart, both landed on x=491 of a 1000-unit track, and one was drawn over the other with nothing to say so. A reader had no axis to read a position against, no way to tell which mark was which milestone, and no key for the dashed marks.
- **Measured, before and after:** ten milestones drew 9 visible marks, now 10, on three rows. In a browser at 390, 768, 1280 and 1440 px, every mark is exactly 8×10 px (it used to scale with the window), the closest pair of one row is 18 px apart at phone width, and both ends keep 14 px of padding with nothing clipped.
- **A guard that passed for the wrong reason, found by trying to break it.** Thirteen deliberate breakages of the renderer were run against the new tests before the tests were trusted; each failed the test meant to catch it. One of them exposed a real fault of this change: a 200-year span drew nine year labels against a stated limit of eight, because both ends of a span are labelled and the step rule counted only the steps. The test had passed solely because the "today" label happened to suppress one of the nine. It now puts today outside each span it measures, so nothing can flatter the count.
- **Alternatives considered:** removing the strip, which the review offered and the maintainer refused, because the dates are worth a picture; collapsing a colliding pair into one mark labelled "×2", refused because it hides a milestone that the numbers can distinguish for free; and keeping the `viewBox` and only nudging the marks apart, refused because it leaves the distortion and would move a mark away from its date.
- **Decided by:** the maintainer's ruling on the review finding, of 18 December 2026 — fix it, do not remove it. The row-stacking rule, the numbering and the caption wording are assistant defaults, awaiting the maintainer's confirmation.

### D224 — A size-chart bar is a share of its row, not a drawing scaled to fit it (2026-12-18)

- **Decision:** the Algorithms size-chart bars are drawn with no `viewBox`: each bar's rectangle is a percentage of its row and its fill pattern is measured in CSS pixels, so a pattern tile is 8×12 px on every screen. The stylesheet gives a bar the height of exactly one tile, and a test holds the two figures in step.
- **Why:** with a `viewBox` of 600 user units and `preserveAspectRatio="none"`, the fill pattern was scaled with the row. Measured in a browser, the white stripe that marks a hybrid bar was 1.5 px wide at a 768 px window and 4.9 px at 1440 px, and the tile was squeezed to under half its intended aspect. The pattern is there so that colour is never the only cue ([D92](#d92--a-status-is-a-shape-and-a-word-never-colour-alone-2026-12-09)); at 1.5 px it had stopped being one on the window sizes most readers use.
- **What did not change:** each bar's share of its row, which is what the chart says. It is 16.8% for the measured hybrid bar before and after, at every width.
- **Alternatives considered:** keeping the `viewBox` and enlarging the pattern to survive the squeeze, refused because the tile would then be wrong at the other end of the range; and leaving it, refused because the review that found the strip's distortion found this one on the same page.
- **An accessibility defect nobody had reported, found by chasing an unrelated distortion.** The instruction was to fix the aspect ratio on a second dated strip. There is no second strip — `dated_strip` has one caller — and following that to its end found the 60 size-chart bars instead, where the measurement showed a D92 cue that had stopped working at the window sizes most readers use. It was not in any review, and it would not have been looked for.
- **Decided by:** the orchestrator's instruction of 18 December 2026 to fix the aspect ratio on both figures of the page, and the orchestrator's confirmation once the second figure turned out to be the size chart rather than a strip. An assistant default, awaiting the maintainer's confirmation.

### D227 — The accent is blue again, and a non-colour cue is what keeps it safe (2026-12-18)

- **Decision:** `--link` returns to `#0b57d0` in the light theme. The dark theme takes `#9ec5ff`, **not** the `#8ab4ff` the site used before [D208](#d208--the-accent-is-deep-teal-and-blue-is-left-to-the-charts-2026-12-17). `--chart-post-quantum` is unchanged, so the accent shares its hex again.
- **Why:** the maintainer asked for the blue back. D208 had moved the accent to deep teal for two reasons, and this reverses one of them: that the maintainer found the blue ugly. Their later preference replaces their earlier one, so the aesthetic ground D208 rested on no longer holds.
- **D208's second reason still holds and is not dismissed.** Blue again means both "interactive" and "post-quantum data". What makes that safe is not the hex but two properties that were measured rather than assumed:
  - **a prose link is identifiable without colour.** The bare `a` rule sets a colour and deliberately no `text-decoration: none`, so every link in running text keeps the browser's underline. That is what WCAG 2.2 1.4.1 asks for, and it holds whatever the hue.
  - **a chart segment is never interactive.** No `.chart-seg` rule sets a pointer cursor, and no chart segment sits inside an anchor in any of the 65 built pages, so a blue bar has never been clickable and the shared hue cannot imply that it is.
- **Why the dark hex changed rather than being restored:** `#8ab4ff` reads **4.36:1** on the dark `--band-in-use-bg` that `.references li:target` paints behind a jumped-to reference, under the 4.5:1 AA asks. That failure predates D208, and restoring the old pair verbatim would have brought it back. `#9ec5ff` reads **5.15:1** there and **10.16:1** on `--bg`, above the teal it replaces on every dark surface.
- **Measured on the light theme:** 6.39:1 on `--bg`, 5.85:1 on `--panel`, 5.30:1 on `--band-testing-bg`, 4.62:1 on `--band-in-use-bg`. Every surface passes AA, each a little behind the teal and none failing.
- **The guard changed shape rather than being deleted.** D208 was held by a test asserting `--link` and `--chart-post-quantum` differ. That assertion went no further than the hex: it would have passed for two blues no reader could tell apart, and it said nothing about whether a link is recognisable. It is replaced by the two properties above, both checked in `tests/test_accent_74.py`, the second against the built pages because the wrapping it forbids would happen in a renderer.
- **Alternatives considered:** moving `--chart-post-quantum` to another colour, so one thing stays blue — rejected because the chart's palette carries its own colour-blind separation measurements against the grey and orange beside it, and the conflict it would resolve is theoretical while the cost is a legend change. And a blue visibly distinct from the chart's, which would have satisfied the old assertion while defeating its intent; recorded here because passing a guard by its letter is worse than replacing it.
- **Decided by:** the maintainer, who asked for the blue and then left the collision's resolution to the assistant's judgement.

### D228 — A search field in the header of every page (2026-12-18)

- **Decision:** the header of every page carries a search field, at the right of its title row, with the placeholder "Search chains, wallets, terms…" and the name "Search the site" for a screen reader. Typing in it needs no click and no menu. Pressing Enter opens the Search page with the words already searched.
- Below the phone breakpoint the field is a popover and a 44 px search icon opens it across the width of the screen; from the breakpoint up the stylesheet lays that same element out in the title row and hides the icon. There is one field and one input in the page at every width, never a second copy to keep in step.
- The field is drawn only on a page the scripts reached, the pattern [D212](#d212--the-phone-menu-is-a-drawer-one-item-a-row-every-row-44-px-2026-12-17) brought in for the theme control: Enter is the script's doing, so without it the field would swallow a query. The bar's own Search link is what shows instead, which is what [D3](#d3--a-search-page-2026-12-10) asks for.
- The field sits in the title row and not in the bar below it, because the bar is the "Menu" button and the drawer it opens and nothing else. A third control between the two would be a third thing in that pairing.
- **Why:** the maintainer: "I have a preference to have the search bar directly accessible on the website instead of the need to click on search."
- **Measured:** at 1280 and 1440 px the field is visible in the header of all 65 pages with nothing clicked, right of the header's middle, in Chromium, Firefox and WebKit. At 390 px the icon measures 44×44 px and one tap opens a field 358 px wide with the cursor in it. No page holds a form; axe reports 0 violations and Lighthouse accessibility 100.
- **Alternatives considered:**
  - a second field at the top of the phone drawer, as the request also offered: refused because it would be a second input and a second search landmark saying the same thing, and the icon beside the title already gives the field in one tap at that width. The drawer keeps exactly one search entry, its own Search link;
  - a dropdown of the first results under the field, which the request put off to later and which this change does not build: the Search page embeds the whole searchable list as markup, 418 KB, and a live dropdown on every page would mean shipping that everywhere.
- **Decided by:** the maintainer asked for the field; its placement, the phone icon and the no-script rule are assistant defaults, awaiting the maintainer's confirmation.

### D230 — "/" puts the cursor in the search field, and Ctrl/⌘+K does not (2026-12-18)

- **Decision:** pressing `/` anywhere on a page puts the cursor in the header's search field, selecting what is in it. It does nothing while the reader is typing in any other field, in the Search page's own box, or in the header field itself, where `/` is a letter. Alt, Control and Command are left alone, so no browser or system shortcut loses its key.
- Shift is deliberately **not** excluded: on a keyboard layout where `/` is typed with Shift, the key the reader pressed is still `/` and they meant the shortcut.
- Ctrl/⌘+K, which the request offered as optional, is **not** taken. In Chromium and Firefox it is the reader's own way to reach the address bar, and this site does not take a key the browser owns.
- **Why:** the maintainer asked for `/`, and for the shortcut not to fire while a screen-reader user is typing in another field.
- **Measured:** `/` focuses the field on `index.html`, `chains.html` and `algorithms/ml-kem.html` in all three engines without typing a character into it; pressed while the Glossary's "Filter terms" box has the focus, the cursor stays there and the box receives "/".
- **Alternatives considered:** Ctrl/⌘+K as well, left out for the reason above; and no shortcut at all, refused because the maintainer asked for one.
- **Decided by:** the maintainer asked for `/`; leaving out Ctrl/⌘+K is an assistant default, awaiting the maintainer's confirmation.

### D233 — The Categories panel ends with a row out to the whole table (2026-12-18)

- **Decision:** the Categories panel carries one more row across its foot, under the five columns and ruled off from them: **"All categories, and where each one stands"**, going to `index.html#categories`. The Learn and About panels have none, because no single page is all of what they list.
- The destination is the home page's status table, which already lists every category with where it stands. Its heading, `<h2>Where each category stands`, **had no `id`** and now carries `categories`. Nothing linked into that heading before, so no published address changes, and the section ids inside the table (`s-networks` and the rest, which the breadcrumbs use) are untouched. The anchor is named once in `render/base.py` and read by `render/home.py`, which writes it, so the link and its target cannot drift apart.
- **Why:** the maintainer: "Could be nice to add an all categories hypertext when you select the categories menu."
- **Not a sixth column, and not a row inside one.** A sixth column would read as a sixth section; a row inside a column would belong to that section. It sits outside the list of columns in the markup as well, which is also what keeps it out of the panel's own link list.
- **The words name the destination** rather than saying "all categories" alone: the page shows each category's status, not a bare list, and the status is the reason to go there. No entry in this log sets a rule for what a link's words must say, so this rests on the wording chosen for this row and not on an earlier decision.
- **Two links to the home page, deliberately.** The bar's "Status" link opens the top of that page; this row opens the table on it. Different places and different words, so neither is the other repeated — but it is the one judgement here most open to being called redundant, and it is recorded as such.
- **It costs no script.** A link needs no behaviour, so nothing was added back to `site.js`, which [D207](#d207--the-headers-section-panels-are-popovers-not-folds-2026-12-17) asks of anything new in the header.
- **Measured in a browser, not read off the stylesheet.** [D225](#d225--on-a-phone-a-panel-is-part-of-the-menu-not-a-card-over-it-2026-12-18) records that the 44 px guard asserts a rule exists, not that a row renders at 44 px. The rendered row: at 390 px the link is **44.000 px tall and 390 px wide** in Chromium, Firefox and WebKit alike, 13 px below the last column; at 1280 px it is 24 px tall, spans 1,083 px of the 1,120 px panel, and sits 12 px below the columns. A keyboard reaches it and it shows a focus indicator in all three engines.
- A dangling anchor cannot ship: pointing the row at a misspelt anchor made `build.py` fail with **65 errors**, one per page, which was measured rather than assumed.
- **Alternatives considered:** a sixth column, and a row inside the first column, both refused above; linking `index.html` with no anchor, refused because it lands at the top of the page and the reader asked for the categories; and adding a new all-categories page, refused because the table already is one and a new page would mean a sitemap entry for a duplicate.
- **Decided by:** the maintainer asked for the link; its place, its words and the anchor are assistant defaults, awaiting the maintainer's confirmation.

### D241 — The overview chart's numbers filter the table under it (2026-12-18)

- **Decision:** on a category page, each number in the overview chart's text ("32 Planned") is a control that filters the table below to exactly those rows. The groups are computed, one per layer and level, by a single function the chart and the rows both call. The chart caption now ends "a row appears once per layer".
- **Why one function:** a chart that states a number and a filter that shows a different set of rows is worse than either alone, because it makes the reader doubt both. `level_group(layer, level)` in `pqsite/render/category.py` is the only place such a group is named, so the segment and the rows cannot disagree. A test holds all fourteen segments to the number of rows carrying their group.
- **Why the words and not the bar:** the control is the segment's number and level word, never the coloured rectangle. A clickable rectangle would be a control a reader tells apart only by colour, which [D92](#d92--a-status-is-a-shape-and-a-word-never-colour-alone-2026-12-09) forbids for a status. The rectangle stays `aria-hidden`, as every chart on this site draws it.
- **Why the build writes words and the script makes the button:** the build writes a plain `<span>` of words, and `site.js` replaces it with a button. So a reader without JavaScript keeps the sentence and never meets a control that does nothing, which is what [D212](#d212--the-phone-menu-is-a-drawer-one-item-a-row-every-row-44-px-2026-12-17) asks of anything new. The existing filter bar solves the same problem the other way, by writing the bar `hidden`; a hidden element could not be used here, because the number has to stay readable.
- **A segment becomes a control only where the table has a filter bar.** That bar's "All" button is the way back. A chart control on a page without one would leave the reader in a filtered view with no way out but a reload, so on those pages the numbers stay text.
- **What was measured on a phone, which changed the design.** At 390 px the Blockchains chart offers fourteen controls. Padded enough to tap, each was **32.3 px** tall inside a **21 px** line box, so controls on neighbouring wrapped lines **overlapped**: the smallest gap between any two was **0 px**, and a tap in the overlap would have hit whichever was painted last. Raising the line height alone did not fix it, because the button inherited it and grew too. Fixing the button's own line height and spacing the lines gives **27.5 px** tall by **40.4 px** wide at the smallest, with a **4.5 px** smallest gap and no sideways scroll, at 390, 768 and 1,280 px. Each of the fourteen was then clicked in a browser: every one filtered the table to the number its own label states, and the bar's "All" restored all ninety rows.
- **Why 27.5 px and not 44 px:** these are words inside a sentence, so making each 44 px would break the line of text they read as. [D212](#d212--the-phone-menu-is-a-drawer-one-item-a-row-every-row-44-px-2026-12-17)'s 44 px is for a menu's own rows, which are laid out as rows and have no sentence to keep. 27.5 px clears the 24 px minimum that applies to a target, and the sentence survives.
- **A view reached from the chart is linkable, like any other.** Pressing a segment writes `#show-level-accounts-production`, and opening that address restores the filtered table and shows the segment pressed. It cost nothing to add: the chart's controls join the same list the bar's buttons are in, which is the list the script already consults when it reads the address. Checked in a browser, not inferred.
- **Every status row now carries `data-groups`, on every category page**, because the level groups are computed from the layers a page shows and not from the `filters` a category declares. That is what lets the chart filter work outside Blockchains. It also changed markup that four test helpers read with a pattern assuming a bare `<tr id="row-…">`, and those were widened rather than the markup narrowed, since the attribute is the point.
- **It is on the nineteen category pages and not on the home chart.** The home chart's bars already carry a link to their category, and the hero's two buttons are that page's answer to "where do I start", so a third kind of control on that screen would compete with both. `home.py` says so where its segments are built, and a test asserts the home page carries no segment control, so leaving it off is a guard rather than an accident. Raised in review as a disagreement with how the plan's open question was worded; recorded as a scope decision rather than smoothed over.
- **Which groups get a button, stated because two seats were about to assume it separately.** A kind-based group keeps its button in the filter bar; a level-based group gets none and is reached only from a chart segment. So this entry adds nothing to the bar: `TABLE_FILTERS` and `FILTER_LABELS` are untouched, and `_filter_bar` iterates a category's declared `filters`, which a computed group never joins. A kind-based group is still declared the same way — an entry in the `tests` mapping of `_filter_groups`, its id in `TABLE_FILTERS` and its label in `FILTER_LABELS` — while level groups bypass `tests` and are computed from the layers. Agreed in review, where the Layer-2 split takes the bar from five buttons to six on its own.
- **How the rebuild was checked, because comparing timestamps lies here.** The obvious test, that every file in `docs/` is newer than the data and code it was built from, reports a stale build when there is none: the build leaves a file alone when its content has not changed, so an untouched page keeps an old timestamp while a data file gets a new one. The check that holds is to build into a separate directory and compare it with `docs/` file by file; identical means `docs/` is exactly what the current sources produce. Written down because three people reached for the timestamps first.
- **It serves more than this chart.** Any stacked chart's segment may name a group, so the algorithm-share chart, if it is ever built, filters the same table through the same function rather than a second mechanism.
- **Alternatives considered:** a clickable rectangle, refused above on D92; one number a row instead of a sentence, refused because the sentence is the chart's text equivalent and splitting it would cost the reading D148 protects; fewer segments on a phone, considered while the controls overlapped and dropped once the measurement showed all fourteen fit; and a filter only above some width, dropped for the same reason.
- **Decided by:** the maintainer asked for interactive breakdowns; the three properties above were the orchestrator's conditions for approving it. The measurements and the 27.5 px figure are assistant defaults, awaiting the maintainer's confirmation.
### D242 — Rows of a status table are separated by 2 px, the separation a phone already has (2026-12-18)

- **Decision:** at table widths, each row of a status table carries a 2 px top rule instead of the 1 px rule every table cell gets. The card layout's own 2 px rule between rows is unchanged; this brings the two into line.
- **Why:** a 1 px rule is too thin for the rows it separates. Measured on the built Blockchains page at 1280 px: a row's median height is **215 px** (91 to 389) and **4.2 rows** fit on one screen, so two adjacent rows read as one block of prose. On a phone the same table reads better, and the 2 px rule between cards is why.
- **What it costs:** nothing. One declaration, no script, no stored state, and a reader with no JavaScript sees it.
- **Alternatives considered:** zebra striping, rejected — it would put the 180 status badges of that page on one of two backgrounds, doubling the contrast pairs the scan of [D162](#d162--wide-tables-reachable-by-keyboard-an-accessibility-scan-before-publishing-2026-12-15) has to clear in both themes, to answer a complaint one rule answers. More cell padding, rejected for the reason in [D243](#d243--a-milestone-cell-carries-the-same-word-budget-as-a-layer-cell-2026-12-18): padding comes out of columns whose text already wraps, so it returns as row height.
- **Decided by:** the maintainer asked for clearer separation between projects; the 2 px rule and the refusal of striping are assistant defaults, awaiting the maintainer's confirmation.

### D243 — A milestone cell carries the same word budget as a layer cell (2026-12-18)

- **Decision:** a row's milestone cell over 25 visible words is a build warning, the same number as the layer cells of [D147](#d147--short-lines-on-long-cells-2026-12-14), counted by the same `visible_words`. The remedy differs: the sentence itself is tightened, because this column has no `short` line to fold into.
- **Why it had no budget:** the layer cells have had one since D147; the milestone never did, and it shows. Measured on the built Blockchains page at 1280 px, the milestone column sets the height of **13 rows of 90** and reaches **317 px** of content while averaging 112.
- **Why the same number and not a tighter one:** so the site has one idea of "too long for a cell" rather than two that drift apart. A tighter budget of 20 words would have flagged 34 cells against 15; which is the right number is a content judgement, and 25 is the one already in use.
- **What it flags today:** 15 cells across nine category pages, the longest at 57 words. None was rewritten in this change: the prose belongs to the pages' own rounds, and a warning does not fail the build.
- **Why not a `short` line for the milestone too:** a layer cell's full text moves to the row's details list, and that list holds the layer texts only. Folding a milestone would need the details list to carry it as well, which is a renderer change rather than a budget. Worth doing if an editorial pass finds a milestone that cannot be said in 25 words.
- **Decided by:** assistant default from the table-readability review, awaiting the maintainer's confirmation.

### D244 — The table heading sticks from 80 rem, and a browser check holds the clip that lets it (2026-12-18)

- **Decision:** from `80rem`, the wrapper of a status table is `overflow-x: clip` instead of `overflow-x: auto`, and the heading row is `position: sticky`. Below that width nothing changes: the wrapper scrolls sideways and the heading does not stick.
- **What it changes about [D150](#d150--no-sticky-table-header-2026-12-14):** D150's reason was right and still is — a sticky element sticks to its nearest scrolling ancestor, and `.table-scroll` scrolls horizontally with no vertical scroll of its own, so the heading had nothing to stick to. What changed is that the wrapper need not be a scroll container at a width where the table fits. `clip` clips without creating a scrollport, which `auto` could not. D150 is not superseded in its reasoning; its conclusion now holds only below this breakpoint.
- **Measured:** the heading sits at the top of the window and stays there with the table's middle on screen, in Chromium 156, Firefox 162 and WebKit 27.2 at 1280 px. The site header is not sticky — its computed position is `static` at 390 and 1280 — so there is no second sticky element to collide with, and the section panels of [D207](#d207--the-headers-section-panels-are-popovers-not-folds-2026-12-17) are in the browser's top layer, above any z-index.
- **The risk the breakpoint answers:** a clipped table wider than its box loses those pixels with **no scrollbar to reveal them**. Measured: the widest status table, Blockchains with 7 columns, cannot be drawn narrower than 1,083 px, so it needs a 1,117 px viewport; at 1024 px, 93 px of its last column would vanish. The narrowest widths of the other 18 tables run from 666 to 1,038 px.
- **Why 80 rem and not 72 rem:** 72 rem (1152 px) would reach more readers and leave 35 px of headroom on the worst page, which one more column or one longer milestone would eat. 80 rem is the breakpoint the stylesheet already has, leaves 163 px, and adds no new breakpoint. Readers between 1024 and 1279 px get no sticky heading; the site has no analytics, by decision, so how many that is cannot be known.
- **The check, because the failure is silent:** `tests/pw/tables.spec.mjs` asserts at this width that no clipped status table is wider than its box, across all 19 pages that have one, and that the heading does in fact stick. `tests/test_table_reading.py` holds the stylesheet side: the sticky rule and the clip live inside the 80 rem block, and `overflow-x: clip` appears nowhere else in the file.
- **Decided by:** the maintainer asked for sticky table headers; the breakpoint, the clip and the browser check are assistant defaults, awaiting the maintainer's confirmation.

### D245 — The filter boxes reserve their own height on a page the script has marked (2026-12-18)

- **Decision:** on a page `theme.js` has marked, a `.table-filter` or `.row-filter` that is still `hidden` keeps its own box in the layout, invisible, so revealing it moves nothing. Both count lines reserve one line of their own font while empty. With no script there is no mark, no reservation and no box.
- **What it answers:** [D204](#d204--the-filter-boxs-layout-shift-is-not-fixed-in-plan-73-and-why-2026-12-17), whose deferral was ruled on by the maintainer on 18 December. Measured before the change, on the built Blockchains page: revealing the two boxes pushed the table down **234 px at 1280 px and 472 px at 390 px**, identically in Chromium and Firefox. The page scored zero for it only because the boxes sit below the first screen, which is the correction D204 already records for Node upgrades.
- **Measured after:** the table sits within 1 px of the same place whether or not `site.js` has run, in all three engines at both widths. A page with JavaScript disabled reserves nothing and still carries the whole table.
- **No height is guessed, and nothing had to be made deterministic.** The space reserved is the element itself, so the reservation cannot drift from the box. That is what D204 refused to do by hand, for a box whose hint sentence wraps to a different number of lines at each width.
- **The 56 px that the element's own height did not cover**, found by the browser check rather than by reading: both count paragraphs are empty until the script writes "Showing 90 of 90" into them, and an empty paragraph has no line box. One line of their own font is reserved instead, which is 28 px each.
- **What this did not trade.** The ruling's route was to hide the hint paragraph visually and reserve the deterministic remainder, which would have taken a visible hint away from sighted readers — D204 calls that "a content call". Reserving the element itself removes the shift **without** touching the hint, so the hint is still shown and nothing was traded. If the maintainer wants it hidden for another reason, that is one line and it is their call, not a layout need.
- **What it costs:** on a page whose script is marked but never arrives, a reader sees blank space where the box would be. That is the only cost, and it needs the script to be blocked after `theme.js` has run.
- **Alternatives considered:** building the box into the HTML and letting the script only wire it, which D204 named and which trades the principle that the page is complete without the script for a control that does nothing; and a reserved slot of a hand-written height, which D204 refused as trading a shift for a gap.
- **Decided by:** the maintainer ruled that D204 be fixed by reserving rather than by drawing a dead control; reserving the element itself, rather than hiding the hint first, is an assistant default, awaiting the maintainer's confirmation.

### D269 — A figure that dates itself is still wrong if it illustrates a superseded design (2026-12-21)

**Decision:** a diagram is held to the same freshness as the row it sits beside.
Dating the figure in its caption does not license leaving a superseded design as
the primary illustration of a current row.

`bitcoin-pq-output-proposals` drew the design of 7 December 2026 — two leaf
types, a Tripwire, and a box stating that wallets must keep a SHRINCS path —
while the Bitcoin row had said since 18 December that the 17 December revision,
renamed Waystone, dropped the Tripwire and the forced SHRINCS path and collapsed
the two leaf types into one with a prefix byte. The figure was placed on
`chains.html` and on `algorithms/shrincs.html`.

**Why:** the figure was honest about its date — its first box and its caption
both said "7 December 2026" — and was still misleading in place. A reader who
looks at the picture rather than the cell was being shown a design the adjacent
text explains has been superseded.

The redraw states two facts the earlier figure could not: that no standalone
secp256k1 option exists, so an address in the new output is safe against a
weakened secp256k1, and that secp521r1 alone is a supported combination and is
not post-quantum. The Tripwire now appears only as something that was dropped.

**Alternatives considered:** keep it as a dated historical figure and add a
second for Waystone (rejected: two figures of one design on one row, with the
superseded one first); remove it (rejected: the row is better with a figure, and
the references were already in the data).

**Decided by:** an assistant default the maintainer accepted, after the
maintainer approved the fix. Found while assessing the workshop deck for figures
worth porting to the site; the deck's own slide is stale the same way, which is
how the site's copy surfaced.

### D286 — A "details" link appears only where there is something to read (2026-12-21)

**Decision:** a row's details section is rendered, and the "details" link in its
name cell is emitted, only when the section would carry something a reader came
for. That means a layer's full text, an "Old keys" answer, an upgrade path, a
"Ready for users" checklist, a detail, a node-upgrades link, a figure, or the
row's channels. The heading, the as-of line and the back-link do not count.

One predicate decides both, so the link and the section can never disagree. Six
rows lose a section they should never have had: HTX, Bitstamp and Poloniex, OCI
Vault, Privacy Cash and RISC Zero. Every one of them keeps its table row, which
is where its status is read.

**Why:** the link promised more and delivered nothing. A reader clicked
"details", moved down the page, and met the row's name, the date it was checked
and a link back to where they came from — not one word they did not already
have. The table already showed those rows' cells in full, which is exactly why
there was nothing left to fold into a section: a cell is folded only when it has
a `short` line, and these cells have none. **The section was empty by
construction, not because anyone forgot to write it.**

**Why channels count as content.** Fifteen further rows render a section holding
only the row's X account or blog. That is thin, but those links appear nowhere
else on the site, and [D46](#d46--social-links-stay-text-no-logos-2026-12-11)
puts them in the details on purpose. A reader who clicks "details" and gets the
project's own account has been told something. Those sections stay.

This is the correction the task needed most: the defect was reported as 21
content-free sections, and only 6 of the 21 are. Treating all 21 alike would have
deleted 15 rows' channel links from the site, and the suite says so — a test
asserts that every row with a handle has a section linking it.

**The predicate reads the data and renders nothing, and this is the part worth
remembering.** Rendering is not free of side effects: `ctx.cite` assigns each
reference its number in call order, and `next_popover_id` does the same for a
term's popover. **Any code that asks "what would this render?" in order to decide
layout will renumber what a reader sees.** The first version of this change asked
exactly that, calling the details renderer from the table row, and it renumbered
the reference markers on every category page — Bitcoin's first milestone
citation became `[2]` instead of `[1]`. No test caught it, because the suite
checks that a reference resolves, not that its number is stable. The conditions
in the predicate therefore mirror the renderer's, and a test asserts on every
page that the link and the section agree, which is what keeps the two in step.

**Why the "Who uses it" links moved.** An algorithm page listed each project
using it with a link to `#e-<row>`, the details section. A row with no section no
longer has that anchor, so those links now point at `#row-<row>`, which every row
has. Three of the six affected rows were linked that way, from ML-DSA, BN254 and
hash-based proofs. The table row is the better target regardless: it is what
`see_also`, the search index, the top-chains list and the Node upgrades page
already use, and it shows the project's status across every layer at once.

**Alternatives considered:**

- **Render the row's own cell text in the section** when it has no `short`
  (rejected: it reprints sentences the reader has just read in the table, two
  clicks from where they already were, and grows every category page to do it).
- **Require `details` on every row** (rejected: it is a content rule answering a
  renderer defect. It would hide the bug behind prose on two rows and leave it
  standing on the rest, and the first text proposed for one of them was
  unsourced, which [D82](#d82--every-status-cites-a-source-2026-12-09) forbids).
- **Suppress the section but keep the link** (rejected: that is the dead end,
  with the anchor gone as well).

**What the reader gains:** every "details" link on the site now leads somewhere
that answers it. A test asserts it on every rendered page, so a row that loses
its last cell text fails the suite instead of shipping another dead end.

**Decided by:** an assistant default, argued from the code and the suite. Not yet
accepted by the maintainer.

### D290 — The imminent-dates band widens to three months rather than vanishing (2026-12-22)

**Decision:** the "Within 30 days" band on the Timeline keeps its rule, and when
no blockchain date falls inside those thirty days it widens to three calendar
months instead of not being drawn.

The heading and the paragraph always name the window the cards were chosen by,
so the page never implies thirty days while showing three months, and the
paragraph says plainly that nothing fell within thirty days when the wider
window is in use.

The band's anchor is now `dates-ahead`, which names neither window, so a link to
it keeps working as the band widens and narrows between builds. It was
`within-30-days`.

Three calendar months, not ninety days: the heading says months, so the
arithmetic counts months, clamped to the shorter month. 30 November plus three
is 28 February.

**Why:** the band disappeared on 22 December 2026 when its only card, Aptos'
governance proposal of the 21st, aged out. A reader who had seen it the day
before got no explanation, and the page quietly lost a section for a reason
nothing on it stated. The maintainer noticed the absence and asked for the
fallback.

**Alternatives considered:** drawing the band with a line saying no date falls
in the window, which was offered and declined in favour of showing the next
dates; and ninety days, rejected because the heading would then not match the
arithmetic.

**Status:** this extends [D236](#d236--within-30-days-the-imminent-few-are-highlighted-and-each-says-how-far-off-it-is-2026-12-18), which set the thirty-day rule and the cap of five.
Both still hold; only the empty case changes.

**Decided by:** the maintainer ("30 days if nothing => add 3 months").


### D304 — A power of two is written `2^n`, not as a superscript (2026-12-22)

**Decision:** the "Stateful (signatures per key)" column of the Algorithms page
writes a power of two as `2^10`, and no longer as a `<sup>` element. The caret
form is already the page's notation for a power of two in prose.

**Why:** a superscript carries its meaning in the markup, not in the text. The
column rendered `2<sup>10</sup>`, and text extraction flattens that to "210", so
a screen reader, a search engine and a copy-paste all read the wrong number.

**Why it is not a cosmetic point:** 2^10 read as 210 is a factor of five in the
wrong direction, and 2^20 read as 220 is a factor of nearly five thousand. The
column exists to tell a reader how many signatures one key allows, so an
extraction that understates it defeats the column.

**Why the caret and not an expansion:** this same page already writes "at most
2^40 signatures per public key" and "more than 2^72 hash evaluations" in its
notes, so the generated column was the outlier. Spelling the value out in
parentheses was the alternative; it breaks down at 2^40, whose expansion is
1,099,511,627,776, and it would have needed a size threshold with no source
behind it.

**Alternatives considered:** Unicode superscript characters, which survive a
copy-paste but are read unevenly by screen readers; and an `aria-label` on a
wrapper, which fixes the screen reader and leaves the search engine and the
copy-paste wrong.

**Decided by:** an assistant default on a seat's reading of a review finding
(O74 algorithms review, §2 #4). Not yet accepted by the maintainer.


### D321 — A busy month of the Timeline is grouped by day, not by topic, and this is not a calendar (2026-12-22)

**Decision:** a month with more than `SPLIT_ABOVE` events on the Timeline is
grouped by day: one `<h4 id="m-YYYY-MM-dDD">` per day with entries, newest
first, under a line saying how much the month holds, a day index linking each
day with its count, and a `<details>` fold giving the same entries by topic.

This replaces the topic split of pq-readability-nav#D16, which gave a busy month
one `<h4>` and list per topic. The month anchor `m-YYYY-MM` and `event_anchor()`
are unchanged, so the Search page's links are untouched.

**Why the topic split had to go:** December 2026 holds 76 of the timeline's 191
fully-dated entries, and the split put them in four topic lists. The page
therefore had no date-ordered way into the month a reader most wants, and no way
at all to ask what happened on a given day. The day index is that way in, and it
is drawn only in months long enough to need it.

**The topic axis survives as an index, not as a second copy.** The fold's summary
carries each topic's count, which is all the old jump line gave, and inside it
each topic lists the days it falls on as links to the same day groups. No entry
text is repeated.

**Why this is not a calendar, which is the question that prompted it.** A
calendar at month resolution would restate a chart the page already draws: the
events-per-month chart (#D20) runs from January 2025 to the newest month with
the zero months included. The only resolution the page lacked is the day inside
a month, so that is the only thing added. A uniform ten-year calendar would also
be 120 grids, 83 of them empty.

**And a heat calendar was refused on a second ground.** The gradient from one
entry a year in 2016–2019 to 76 in one month is partly the field moving and
partly what a tracker records about the present against the past, and nothing in
the data separates the two. A drawn gradient would make that the loudest claim
on the page while giving a reader no way to discount it.

**An entry the build cannot place fails the build.** `day_group_key` raises on
any date that is neither a day nor a month, so the month's lists and its own
counts cannot disagree by one. None of the sixteen month-only entries falls in a
busy month today, so the "no day given" group is exercised by a fixture in
`tests/test_timeline_days_74.py` and nowhere else; without it the path would
ship having never been drawn.

**A month still running says so.** The count line of the month the page was built
in adds that the month was not over on the build day, because such a month
empties out towards its end for a reason that is not "nothing happened"
([D222](#d222--a-page-dated-by-the-build-says-so-instead-of-promising-dates-that-are-still-ahead-2026-12-18)).
No wording speaks of the reader's own today.

**The day index is a list and not one line of prose,** because its items are
parallel and a month of 31 days would run past the 80 words a paragraph of this
site keeps to. Rendering it as one wrapped line is a CSS change that was not
made here.

**What was deliberately left out:** the drawn seven-column grid, its CSS and its
media query. The maintainer refused them for now, and refusing them costs
nothing: the navigation is in the text, so there was never anything only the
picture could reach. The grid would also have needed a third cell state, for the
days of a running month that have not happened.

**Alternatives considered:** keeping the topic split and linking each day cell to
that day's first entry, which lands a reader on one of twelve with the other
eleven scattered across three lists; a grid for every month with entries, which
spends 35 cells on October 2026's two; a recent window of twelve months, where
seven hold six entries or fewer; naming December 2026 in the code, which stops
being true; and a separate page, which would add a sitemap URL and a third place
for the same dates to drift.

**Decided by:** the maintainer chose the day index without the grid, and the
topic cross-index, from a seat's proposal of 22 December 2026. The threshold,
the wording, the raise and the fixture are assistant defaults under that choice.

**Status:** supersedes pq-readability-nav#D16 in part — that log is not in this
repository, so the supersession is recorded here. The threshold #D16 set is
kept and still decides which months are busy; only the grouping inside such a
month changes.

### D378 — A row's name opens its details, and the project's website is cited there (2026-12-24)

**Decision:** the name in a category table links to the row's own details section on the same page. The project's
own website, the row's `url`, moves into that section's "Channels" line, before the X account and the blog. The
separate small "details" word beside the name is gone: the name is that link now.

**Why:** the name was a link off the site. It is the largest, most obvious target in the row and the one a reader
clicks first, and clicking it left the tracker for the project's marketing page — which says nothing about what
the row grades. The thing a reader actually wants from a row, its sources and its full cell texts, sat behind a
0.8 rem word beside it.

**Nothing is lost.** The website is still one click away, now as a named link among the project's own channels,
which is where a reader looking for the project rather than for its post-quantum status will find it.

**No earlier decision set the old behaviour.** It was in the first commit of the site engine and was never
recorded, so this supersedes nothing. [D286](#d286--a-details-link-appears-only-where-there-is-something-to-read-2026-12-21)
is extended, not reversed: its predicate still decides whether the section and the link exist, and `url` is now
one of the things that counts as content, for the reason D286 gave for counting an X account — it is published
nowhere else on the site. Five rows that had no section draw one again, carrying their website: HTX, Bitstamp,
Poloniex, OCI Vault and Privacy Cash. [D6](#d6--links-to-other-sites-open-in-a-new-tab-2026-12-10) still holds for
the website link itself, which opens in a new tab with its "↗".

**The website is a channel, not a reference, so it carries no dates.** The project's homepage supports no
statement the row makes: the claims are carried by the numbered markers in the cells, each with its publication
and access dates. Citing 336 homepages as references would have put 336 dated sources on the References page that
no cell cites, and given every row an access date nobody will refresh.

**The mechanism is the section the site already has, not a `<details>` element in the cell.** The details are a
`<section class="entry" id="e-<row>">` under the page's "Details" heading: static HTML, no script, no change to
the content security policy, and it already holds a heading, an as-of line, a channels paragraph, a list, figures
and a back-link. An in-cell `<details>` fold was weighed and refused on three counts: it expands in the document
flow, which is why the header's section panels stopped being folds
([D207](#d207--the-headers-section-panels-are-popovers-not-folds-2026-12-17): opening one moved `<main>` down by
105 to 258 px); it would put a disclosure inside a sortable, filterable table cell, where its open state survives
neither a sort nor a filter; and it cannot carry what this section is about to be asked to carry.

**What it is about to be asked to carry, which is why the mechanism matters.** The maintainer intends the details
to become a summary layer: a short summary, the sources, and a link out to a dedicated page for the few chains
that earn one, Bitcoin and Ethereum first. The section takes all three with no rebuilding — another list item for
the link, a paragraph for the summary. A fold inside a table cell would not have.

**The risk worth naming for those pages:** a deep page that restates a row's facts will drift from the row, and
this repository has been bitten by exactly that. A deep page should render from the same `data/categories` entry
the row renders from, with its own prose only where it adds something the row does not claim.

**Measured:** 338 rows on 21 category pages take the new name cell; 336 of them gain a website line in their
details, the two without a `url` being Gram Wallet and FBTC. axe-core 4.14.1 reports 0 violations on the
Blockchains, Exchanges, HSM/KMS and Changelog pages at 390 and 1,280 px in light and dark, and the two
needs-review rules come back with the same element counts as the same scan of the published pages, so the change
introduces none. Reference markers were checked for the renumbering hazard D286 names: all 662 markers on the
Blockchains page keep their numbers.

**Alternatives considered:**

- **Keeping both links**, the name to the details and the small word beside it (refused: two links to one anchor,
  and 338 extra tab stops across the site for no information).
- **Citing the website as a dated reference** in `data/references` (refused above).
- **Making the section's heading focusable with `tabindex="-1"`** so keyboard focus follows the jump rather than
  only the scroll (not refused, and not done here: it changes the markup every test that reads a details section
  matches on, in six places across five files, and other seats are writing to this worktree today. It is the
  right next change to this mechanism and is recommended to the maintainer as its own).
- **A visible cue beside the name** saying where the link goes (refused: the absence of the "↗" is already the
  site's cue that a link stays on the page, and the hidden ": details" tells a screen reader).

**Decided by:** the maintainer ("when you click on the blockchain hypertext in the table … I would like that when
you click it show the details, the blockchain website is then put in details alongside the other sources"). The
mechanism, the channels placement and the refusal to make the website a reference are assistant defaults under
that instruction.

### D383 — A dedicated chain page lives under `chains/`, and the row's details are how a reader reaches it (2026-12-24)

**Decision:** a dedicated chain page ([D381](#d381--a-chain-with-more-material-than-a-row-can-hold-gets-a-page-of-its-own-and-one-page-shape-serves-every-such-chain-2026-12-24)) is served at `chains/<row id>.html`. It is reached from one link, the first item of that chain's details section on the Blockchains page, and from the sitemap.

**Why a folder.** Ten such pages at the top level would crowd the site root, and the repository already puts a per-item page in a folder of its own: `learn/` and `algorithms/`. `chains/bitcoin.html` beside `chains.html` reads as the Bitcoin page of the Blockchains section, which is what it is. There is no `chains/index.html`: the Blockchains page is the index, and the breadcrumb and the page's own first line both lead back to the row.

**Why the row's details and not the Categories menu.** The maintainer's words were "a link toward this page could be put in the corresponding details of the blockchain". Ten chain links in the Networks column would double it, and a reader looking for Bitcoin's depth is already on the Bitcoin row. The link is the first item of the details, before the layer texts, because it is the one item that leads somewhere the details cannot take a reader.

**The link is not a reference and carries no dates.** The page it leads to is built from that very row, so it supports no claim the row does not already cite.

**The page carries an "On this page" fold**, as the long pages do (pq-plan73#D82): it gathers nine or ten sections, and a reader who came for the upgrade path should not scroll the schemes to find it.

**It is deliberately not a separate item on the Search page.** The chain already has one search item, which leads to its row, and the row leads here; two items for one chain would compete with each other for the same words.

**The page's markup is the category page's markup.** A section that shows the row's graded cells, its details or its "Ready for users" checklist renders the same blocks the row's details render, in the same tags, so a cell is a list item here as it is there rather than recast as a paragraph. The stylesheet gains six rules, all spacing: the list of graded cells drops its bullets, because each item carries the layer's own heading.

**Accessibility, as built:** axe-core 4.14.1 on `chains/bitcoin.html` at 390 px and 1280 px, in light and dark, found no violation. Two needs-review rules came back, both the site's existing patterns and both already triaged on 2026-12-15: `color-contrast` on the level badges' `aria-hidden` shape characters, and `label-content-name-mismatch` on the glossary "?" buttons. No request left `file://`. The page adds no script, and the one diagram is the `<img>` of an SVG the site already ships.

**Alternatives considered:** `bitcoin.html` at the top level, rejected for the crowding above and because a chain id could one day collide with a category's; a page in the Categories menu's Networks column, rejected above; a link on the row's name instead of in its details, rejected because [D378](#d378--a-rows-name-opens-its-details-and-the-projects-website-is-cited-there-2026-12-24) gave the name to the details section and a reader clicking a name should land in one place on every page.

**Decided by:** the maintainer asked for the link in the row's details. The URL shape, the fold, the search choice and the menu exclusion are a seat's defaults.

### D391 — The "Ready for users" checklist is drawn on a chain's own page as well, and the badge is not (2026-12-25)

**Decision:** a chain's dedicated page draws the "Ready for users" checklist from `ready_block`, the same helper the Blockchains page uses, where that chain's row has a `ready` block. The "n of m" badge stays on the Blockchains table alone. `tests/test_ready_terms_72.py`, `ReadyRenderTest.test_no_other_page_or_row_shows_a_block_or_badge`, now says exactly that: no page but `chains.html` carries a badge at all, and every other page carries one checklist where it is the dedicated page of a chain whose row has `ready`, and none otherwise.

**Why: the test was behind [D381](#d381--a-chain-with-more-material-than-a-row-can-hold-gets-a-page-of-its-own-and-one-page-shape-serves-every-such-chain-2026-12-24), and this brings it level.** The assertion was right for the site it was written for, where the checklist lived on one page. D381 put "Ready for users" in a chain page's section list and the renderer draws it through the category page's own helper, so one checklist is never described in two ways; the assertion was not revisited then. Bitcoin's row has no `ready` block, so the first chain page never exercised it, and it failed the moment a page for a chain that has one was built.

**The badge is different, and stays where it was.** It exists to fold a row's checklist into its Accounts cell on a table that has no room for the list. A page with the list in full has nothing to fold, so a badge there would be a second link to a block a reader is already looking at.

**The test is derived, not enumerated.** It reads the allowed pages from `sitedata.CHAIN_PAGES`, so a chain page added later needs no edit here, and a block rendered on a page that has no business drawing one still fails.

**Alternatives considered:**

- leaving the checklist off the chain pages, rejected because "can a holder use this today" is what a reader of a deep page about a shipped chain came to ask, and D381 listed the section;
- keeping the assertion and weakening it to the badge alone, rejected because it would stop catching a checklist rendered on an unrelated page;
- naming the allowed pages in the test, rejected because it would need an edit for every chain page added.

**Decided by:** a seat, as a consequence of D381, as a default for the maintainer to accept or refuse.

### D406 — A chain diagram's boxes carry the role palette's border, not its fill alone (2026-12-25)

**Decision:** the seven chain diagrams added in [D404](#d404--every-chain-page-draws-a-diagram-and-each-one-is-that-chains-own-2026-12-25) are built from the `pq`, `risk` and `neutral` rectangle stereotypes of `diagrams/_style.iuml`, so every box carries a border colour **and** a border style: bluish green thick, vermillion solid, dark grey dashed. None uses PlantUML's activity steps, whose boxes take a fill from the palette but keep one grey border for all of them.

**Why: the pale fills are indistinguishable for a red-green reader, measured.** Between the three fills the CIE76 delta E falls to 3.3 — post-quantum against neutral, under deuteranopia — and to 7.9 between the risk fill and the post-quantum one under protanopia; below about 10 two colours look the same. Between the three border colours the worst pair is 21.8. The border is what a colour-blind reader can read, so the border has to carry the category.

**Two diagrams were redrawn for this.** Algorand's and Aptos's were first written as activity steps, following the Solana diagram already on the site, and were converted to rectangles once the check was run. Each box's lead phrase still names its own meaning in words, which is the second cue the rule asks for on top of the border.

**Checked on the rendered figures, not only on the hex codes.** All seven were simulated (Machado, Oliveira and Fernandes 2009) and the four views of each — normal, deuteranopia, protanopia and greyscale — were looked at. In every simulated view the thick, solid and dashed borders stay apart, and the bold lead phrase of each box says in words what its colour says.

**Not done here:** `solana-pq-key-registry` and `harvest-vs-forgery`, the two older activity-step diagrams, keep one grey border for every box and rely on their labels alone. Redrawing them is a change to figures this work did not touch, so it is left to the maintainer.

**Alternatives considered:**

- keeping the activity style for consistency with the two older diagrams, rejected because a reader who learns the border language on one page should not lose it on the next, and the accessible style is the one worth spreading;
- darkening the fills so they separate, rejected because black text on them would fall below the contrast the site's figures hold — at least 17:1 on each of the three today — and the palette's own rule is to keep fills pale and let the border do the work.

**Decided by:** a seat, as a default for the maintainer to accept or refuse.

**Status:** extended to the two older figures that had the same defect by [D416](#d416--the-last-two-figures-that-carried-their-role-in-the-fill-are-redrawn-and-one-named-figure-never-had-the-defect-2026-12-25).

### D416 — The last two figures that carried their role in the fill are redrawn, and one named figure never had the defect (2026-12-25)

**Decision:** `solana-pq-key-registry` and `ethereum-validator-key-registration` are redrawn from PlantUML activity steps to the role-palette rectangles of [D406](#d406--a-chain-diagrams-boxes-carry-the-role-palettes-border-not-its-fill-alone-2026-12-25). Their wording is unchanged but for the byte correction [D417](#d417--the-registration-figure-said-72-bytes-where-eip-8483-says-80-and-one-claim-in-it-is-older-still-2026-12-25) makes. Every figure on the site now carries its role in its border.

**Why the shape had to change, and not just a colour.** PlantUML honours a fill on an activity step and ignores a border colour on one: `:step;<<#D8F1E9;line:#009E73;line.bold>>` parses, renders and leaves the border the default grey. There is no way to give an activity step the palette's border, so the two figures became rectangles.

**A correction to the record.** A seat reported `harvest-vs-forgery` as one of the two older activity-step figures. It is not: it is built from the `pq`, `risk` and `neutral` rectangle stereotypes already, and its rendered SVG carries `#009E73` at thickness 3, `#D55E00` and dashed `#555555`. It needed no change and none was made. `ethereum-validator-key-registration` did have the defect and had not been named, which the same scan found.

**What the scan was.** Every source in `diagrams/` was counted for activity steps, for rectangles and for raw fills against palette stereotypes, and the rendered SVGs were read for their stroke colours. Two sources used activity steps with raw fills; the rest were already stereotyped rectangles or uncoloured sequence diagrams.

**The branch at the fork is now two boxes with labelled arrows**, not a diamond, because a rectangle diagram has no `if`. The two outcomes carry "Registered" and "Not registered" in their own labels as well as on the arrows, so the branch does not depend on the picture's shape either.

**Checked:** both were simulated for deuteranopia, protanopia and greyscale and the four views of each were looked at. The thick, solid and dashed borders stay apart in every view.

**Decided by:** the team lead, ruling that an established finding must be applied to the figures already published. The correction about `harvest-vs-forgery` is the seat's, against its own earlier report.

### D394 — The home page's stacked chart becomes a wall of one square per entry (2026-12-25)

**Decision:** the home page's stacked bar chart is replaced by a wall of 439 squares, one per entry per row drawn, each linking to its row. Five totals sit above it and a "What each level means" list below it gives all nine levels their shape and their word. The chart does not return beside the wall, and a test asserts it does not, because the two would state the same counts twice.

**Why: the chart compressed 439 entries into four colour bands, and the compression misstated a figure.** A reader adding up the "No plan" band read **197** of the 439 squares as projects that had published nothing, when 176 were and 21 were the site's own abstentions. The split that repairs this is [D395](#d395--the-no-plan-band-splits-into-two-home-totals-2026-12-25); the error was 21 squares and the figure misread was 197.

**The wall also gives a reader something the chart could not: their own project.** A bar says how many rows are at a level and a square says which row, so a reader looking for one chain reaches it from the figure rather than scrolling the table to find it.

**The key changed shape with the figure, and both rules behind it still hold.** [D210](#d210--the-legend-is-the-key-to-the-charts-each-level-carries-its-texture-2026-12-17) makes the legend the key to a chart by giving each level a texture, and a wall of squares has no texture to key; the rule is met the other way, in that every level the wall draws is named **and shaped** in "What each level means". [D211](#d211--the-home-page-carries-the-legend-2026-12-17) asks the home page to carry the legend, and that list is what carries it.

Each square is 22 px with its level's shape at 13 px inside it, so colour is nowhere the only channel on this page either.

**Alternatives considered:**

- keeping the chart and adding the wall below it, rejected because two figures stating the same counts invite a reader to look for a difference between them;
- keeping the chart and splitting only its bands, which is [D395](#d395--the-no-plan-band-splits-into-two-home-totals-2026-12-25) alone, rejected because it repairs the arithmetic and leaves a reader still unable to find a project in the figure.

**Decided by:** the maintainer, on 25 December 2026.

**Status: accepted on 25 December 2026, and applied on 27 December 2026 in the change that applies the v0.5.0 design.** It is listed under Unreleased in the changelog, published before it is cut as v0.5.0.

### D395 — The "No plan" band splits into two home totals (2026-12-25)

**Decision:** the legend's four colour bands become five totals on the home page. The "No plan" band splits into "No plan found" (`none`) and "Not covered or n/a" (`not-covered`, `na`).

**Why:** `none` is a statement about a project — no plan was found. `not-covered` and `na` are statements about this site — a layer it does not grade, or one that does not apply. Under one band a reader adding it up reads every square in the band as a project that has published nothing.

**The numbers, with their scope.** The band holds **197** of the wall's 439 squares, and **21** of those are the site's own abstentions: 3 `not-covered` and 18 `na`. So a reader counting the old band read 197 projects as having no plan when 176 did; the error was 21 squares, and the figure misread was 197.

That scope is the wall and the counts table below it: **one square per entry per row drawn**, a row being a category or one of its layers. Counting instead every layer of every entry in `data/categories/` — layers no home row draws included — gives a larger set, and no figure on the home page reports it. Two correct counts over different sets, not a disagreement.

**One thing not to re-open:** the home page carries 448 `tile` spans and the wall's note says 439. Both are right. The nine extra are the level swatches inside the five total buttons; the wall itself draws exactly 439, which matches a recount from `data/categories/*.json` made without the renderer.

**Decided by:** the maintainer, on 25 December 2026, who called it the strongest argument in the redesign: a published figure misstating itself rather than a presentation choice.

An earlier draft of this reasoning said a reader "would have read 21 of them as projects without a plan". That understated the defect by an order of magnitude while appearing to quantify it, since 21 is the size of the error and not the size of the figure misread. Corrected 2026-12-25.

**Status: accepted on 25 December 2026, and applied on 27 December 2026 in the change that applies the v0.5.0 design.** It is listed under Unreleased in the changelog, published before it is cut as v0.5.0.

### D396 — Refused: the search field leaves the header for the home page (2026-12-25)

**Decision:** refused. The search field stays in the header on every page, where it already was. The proposal moved it out of the header and into the body of the home page.

**Why the maintainer refused it:** searching from page nine would then need a trip home first. A field in the header is reachable from wherever a reader has got to, and that is most of what it is for.

**This decision originally bundled two changes, and the bundle is the part worth remembering.** It carried the search field leaving the header together with the home `<h1>` becoming a question. Both were refused, but **separately and for different reasons** — the field for the reason above, the heading because a page should say what site it is ([D423](#d423--refused-the-home-h1-asks-the-question-instead-of-naming-the-site-2026-12-25)).

Had they stayed bundled, a refusal reasoned entirely about a search field would have decided a heading too. The split is why the heading got its own hearing, and a later reader should not conclude that the bundling made no difference.

**Applied, not only recorded.** The draft's `header_field` switch and its `search_field(ctx, popover)` split are gone: `page()` is back to its tracked signature and the field is built by a private helper with the popover always on, so the refusal leaves the code smaller than the proposal would have.

**Residue removed on 27 December 2026.** The draft still shipped `setUpSuggestions` in `site.js`, about 100 lines answering the home-page field this refusal kept out, unreachable on every page, with its `.search-suggestions` rules. The privacy page also said the script names projects as you type and that the field is large on the home page. All of it went in the change that applies the v0.5.0 design, so the shipped code matches the refusal.

**Decided by:** the maintainer, on 25 December 2026.

### D397 — A category page puts its rows before its figures (2026-12-25)

**Decision:** a category page puts its status table first. "Reading this table", the legend, the legend note, the level summary and the overview chart all follow the rows. The order *within* "Reading this table" is unchanged: legend, summary, overview.

**Why:** a reader arrives at a category page for its rows. The legend and the chart are reference material consulted once a row has raised a question, so putting them above the rows makes every reader scroll past an answer to a question they have not asked yet.

#### Scope: the top-chains list is navigation, not a figure

**The Blockchains page's "ten best-ranked chains" list stays above the table.** Its items link to `#row-x` and do nothing else, so it is navigation rather than a figure, and this decision does not reach it. A list whose only purpose is to take a reader to a row is of no use once they have scrolled past the rows.

**How it surfaced:** the list was nested inside the overview `<figure>`, so applying this decision carried it below the table with the chart. Nothing here intended that, and it became visible only once the rule was applied and a test pinning the old order failed. The figure is now split and `top_chains_figure` is its own section.

**Decided by:** the maintainer, on 25 December 2026, for the decision and for the scope note.

**Scope note superseded on 2026-12-28 by [D454](#d454--the-top-ten-list-moves-below-the-blockchains-table-folded-2026-12-28):** the top-ten list now sits below the table, folded.

**Status: accepted on 25 December 2026, and applied on 27 December 2026 in the change that applies the v0.5.0 design.** It is listed under Unreleased in the changelog, published before it is cut as v0.5.0.

### D398 — A category page shows its rows as a list beside one row's details (2026-12-25)

**Decision:** on a category page of 40 rows or more, the rows become a narrow list of name and status and the row a reader picks opens in a panel beside them, holding every column the list is not showing. "Full table" puts the whole table back. Every other category page opens as the whole table, and the switch is on both, so either view is one press away.

Three conditions ship with it, and none of them is a follow-up: the switch says how many columns the full table adds, per page ([D413](#d413--the-switch-says-how-many-columns-the-full-table-adds-2026-12-25)); the choice is in the address and nowhere else ([D415](#d415--the-chosen-view-lives-in-the-address-and-nowhere-else-2026-12-25)); and the filter hint says a row can match on a word in a column the list is holding ([D414](#d414--the-filter-hint-says-a-match-can-sit-in-a-folded-column-2026-12-25)).

**Why:** Blockchains is eight columns wide, and on a phone the card layout turns one row into a screen and a half. The list puts seventeen rows on a desktop screen against four, and the panel is where the detail goes instead of being cut.

**The three conditions are what keeps the fold honest:** a reader is told what is behind the switch, can share the view they are looking at, and is not shown a filter result that looks wrong.

#### Scope: the 40-row threshold

**The maintainer accepted this on pages of 40 rows or more, which is Blockchains alone, one page of twenty-one.** `LIST_FIRST_ROWS = 40`. The threshold is recorded here as this decision's scope rather than as an entry of its own, because it is the scope the decision was accepted with and not a second decision.

**Why 40:** the list is for pages where scrolling is the problem, and only one page has that problem. Blockchains has 101 rows and the next page has 23, so any threshold between 24 and 101 gives the same split; 40 has nothing near it on either side.

**Rendered height says the same.** Blockchains is 276,086 px of full table on a phone and the next page is 43,917 px, and 40 rows is roughly 75,000 to 110,000 px — about twice the longest page that is not Blockchains.

**Why rows and not height:** the renderer has the row count at build time and cannot know the rendered height, so a height key would need a build-time proxy, which is the row count again. Height also moves with every prose edit, so a page's default would flip silently when someone lengthened a cell, with no test to notice.

**Alternatives considered:**

- list-first everywhere, which the maintainer refused: on `bridges`, `oracles`, `smart-wallets`, `software-wallets` and `stablecoins` the list hides 3 of 5 columns, and those pages have a few dozen rows and never had the length problem the default is for;
- table-first everywhere, which leaves the page a reader scrolls most at 276,086 px on a phone;
- dropping the panel altogether, which is the largest single piece of the new JavaScript at 8,187 B of 19,470 B, with 6,803 B of CSS behind it.

**Decided by:** the maintainer, on 25 December 2026, over a draft that had offered the list as the second view and on every page. They were told the threshold makes the list the default on one page in twenty-one and confirmed that is what they want.

**Status: accepted on 25 December 2026, and applied on 27 December 2026 in the change that applies the v0.5.0 design.** It is listed under Unreleased in the changelog, published before it is cut as v0.5.0.

### D399 — Refused: a page's sources fold behind a click (2026-12-25)

**Decision:** refused. A page's references stay open, as a plain `<ol>` under a "References" heading. The proposal folded them into a closed `<details>`.

**Why the maintainer refused it:** on a site whose argument is that its figures are traceable, the evidence does not go behind a click. The source list is also what tells this tracker apart from the aggregators it will not copy from, so it is the last thing to hide.

**This changes no source policy.** Which sources count, how they are cited, and the two dates each carries are all untouched; the proposal was about presentation alone, and so is the refusal.

**What the refusal removed.** The three `.ref-fold` rules left the stylesheet as dead code, including a `@media print` rule for `::details-content`, and the `hashchange` listener the proposal added to open a fold around a linked reference went with them, since nothing links into a fold any more.

**Residue removed on 27 December 2026.** The draft still carried the fold's comment in `style.css`, with no rule under it. It went in the change that applies the v0.5.0 design.

**Decided by:** the maintainer, on 25 December 2026.

### D400 — The site serves its own subset of Archivo, renamed, on headings only (2026-12-25)

**Decision:** a subset of Archivo variable, renamed "PQ Tracker Sans" for the licence reason below, is served by the site from `static/fonts/` and applied to headings only. The body stack stays `system-ui, …`, and `templates/base.html` preloads the latin subset between `theme.js` and the stylesheet.

**Why headings only, and why that is measured rather than a taste.** With the typeface in the running text, axe reported `target-size` failures on reference links — 54 of them, at serious impact. `line-height: 1.75` left 54, padding on `.ref a` made it 86, and moving the typeface to headings cleared it to 0.

**A note on how the question was put.** The draft already applied Archivo to headings only, for the reason above, when the maintainer was asked whether to keep the typeface at all, and the question offered headings-only as though it were a change. Their answer and the draft agree; the record says so rather than implying a second decision was taken.

**The licence was checked because the maintainer asked for it to be.** Archivo is by Omnibus-Type, font version 2.001 read from the files' own name table, under the SIL Open Font License 1.1, Copyright 2020 The Archivo Project Authors. `OFL.txt` sits at `static/fonts/OFL.txt` and reaches the build because `build.py` copies `static/` with `shutil.copytree(..., dirs_exist_ok=True)` and filters nothing, so it is served beside the two woff2 files.

**The notice travels inside the binaries too.** Name record 0 of both files carries the copyright line and record 14 the licence URL. Record 13, the licence text itself, is absent from both, which is what `OFL.txt` is there for.

**The subsets are renamed, because the Reserved Font Name is a licence term and not a style choice.** The files served are glyph subsets, which the OFL counts as a Modified Version, and "Archivo" is a Reserved Font Name that clause 3 bars a Modified Version from carrying. Their internal family name was "Archivo SemiBold" — from the variable axis default of 600, not from a static cut — and is now **"PQ Tracker Sans"**, which the stylesheet declares and the served files are named for.

**What changed and what deliberately did not.** Name records 1, 3, 4, 6 and the nine instance PostScript names were rewritten; record 0's copyright line and record 14's licence URL were not, because the OFL requires the notice to travel with the font. Record 10 was added and says the font is a glyph subset of Archivo by Omnibus-Type renamed under clause 3, so the derivation is legible from inside the binary. `OFL.txt` still ships beside both files.

**The glyphs are untouched, which is why the measurements above still stand.** Only the name table was rewritten, so the coverage (230 and 262 characters), the glyph order (302 and 305), the `wght` axis at 100–900 and all nine named instances are identical to the files the `target-size` figures were measured on. Renaming through a name-table rewrite rather than a fresh subset of the upstream variable font was the deliberate choice: regenerating would have had to reproduce the subsetter's exact unicode ranges, and a one-glyph difference would have silently invalidated those figures for no gain.

**The common practice was put to the maintainer and declined.** Google Fonts and Fontsource both serve subsets under the original family name, so shipping as-is with the reasoning recorded was a real option and is what nearly every site does. The maintainer chose the rename, so that the design ships unambiguously inside clause 3 rather than inside a widespread reading of it.

**It is now held by a test.** `tests/test_local_font.py` reads every font file the stylesheet serves and fails if any name record outside 0, 10 and 14 carries "Archivo", or if the family is not "PQ Tracker Sans". Checked against the original binary, which the test rejects on thirteen records.

**The About page corrected on 27 December 2026.** The draft's About page said "The typeface is Archivo" for files served as PQ Tracker Sans on headings only. It now says the headings are set in PQ Tracker Sans, a subset of Archivo renamed as the licence requires, and that the running text keeps the reader's system font.

**A limit of the figures above, noted 27 December 2026.** A browser refuses a font asked for by a page opened from `file://`, and the axe scan of the built site runs on `file://`, so it drew the headings in the fallback font. The real typeface was checked in rendered pages, with the font loading confirmed over a local HTTP server. The "54 checks" figure was therefore not reproduced by axe; a scan over HTTP can settle it.

**Alternatives considered:**

- a web font host, refused by the site's own rules before taste came into it: the CSP names `'self'` only and the site makes no third-party request;
- no custom typeface, which is what the site does today and what a refusal would have returned it to.

**Decided by:** the maintainer, on 25 December 2026, having asked for the licence terms to be verified. The Reserved Font Name point was a seat's finding, reported rather than acted on, and the rename is the maintainer's ruling on it the same day. The new name is a seat's choice under that ruling.

**Status: accepted on 25 December 2026, and applied on 27 December 2026 in the change that applies the v0.5.0 design.** It is listed under Unreleased in the changelog, published before it is cut as v0.5.0.

### D401 — The squares' palette, and the edge on a pale fill (2026-12-25)

**Decision:** the research fill changes from `#cfcaf7` to `#bfb4f8`, and the four pale fills carry `box-shadow: inset 0 0 0 1px currentColor`.

**Why: two measured failures in the palette the preview shipped.** Research against "no plan found" fell to **9.1** CIE76 delta E under tritanopia — a FAIL under the project's threshold of 10, where two colours look the same — and reads 16.1 at the new value. Separately, each pale fill's own edge against the page fell to between **1.25:1** (light, "no plan found") and **1.61:1** (dark, research), against the 3:1 that WCAG 1.4.11 asks of a graphical object; the inset ring, in the fill's own letter colour, reads 6.24:1 to 11.31:1.

**Why this took no ruling.** It repairs a defect the preview shipped rather than changing anything the site claims, and fixing a defect is not a decision about the site's content. It is recorded because the measurements are the reason, and a later reader changing a fill needs to know the constraint exists.

**The same failure mode was found independently the same day**, in the chain diagrams, where three roles were separated by fill alone. Colour carried meaning with no second channel in both places, which suggests the palette is easier to extend than the rule about it is to remember.

**Decided by:** a seat, as a defect repair; the maintainer was told it was one and did not need to rule.

**Status: accepted on 25 December 2026, and applied on 27 December 2026 in the change that applies the v0.5.0 design.** It is listed under Unreleased in the changelog, published before it is cut as v0.5.0.

### D402 — The status wall is one tab stop per line (2026-12-25)

**Decision:** the status wall is one tab stop per line. `oneStopPerLine` keeps one square of each row in the tab order and moves within the row on Left and Right, with Home and End going to its ends. The squares carry no `tabindex` in the markup.

**Why: the preview's wall had no keyboard access at all.** All 439 squares carried `tabindex="-1"`, which takes an element out of the tab order while leaving it focusable from script, and the preview shipped no script to focus them. So its `:focus-visible` rule styled a state that could not occur, and a keyboard reader could not reach a single square.

**Why one stop per line rather than 439 stops.** A wall is a grid, and tabbing through 439 of anything to pass a figure is its own barrier; the roving pattern is what a grid is expected to do.

**Why this took no ruling.** Like [D401](#d401--the-squares-palette-and-the-edge-on-a-pale-fill-2026-12-25), it repairs a defect the preview shipped. Neither changes what the site says about any project.

**Decided by:** a seat, as a defect repair; the maintainer was told it was one and did not need to rule.

**Status: accepted on 25 December 2026, and applied on 27 December 2026 in the change that applies the v0.5.0 design.** It is listed under Unreleased in the changelog, published before it is cut as v0.5.0.

### D403 — Refused: a "Show only" button per level per layer on every category page (2026-12-25)

**Decision:** refused as proposed. The "Show only" buttons — one per level per layer, filtering the table — render on the Blockchains page alone, of twenty-one category pages. The proposal put them on every category page.

**Why the maintainer refused it:** on a page of four to twenty rows the buttons take more room than the rows they filter. Blockchains has 101 rows and the next page has 23, so it is the only page where filtering saves a reader anything.

**Applied as a condition on the bar, not as a second code path:** `_filter_bar` renders its level groups only where the category asks for filters, so the twenty other pages keep the text filter and lose the buttons.

**Decided by:** the maintainer, on 25 December 2026.

### D412 — The home counts table names its rowgroups instead of heading them (2026-12-25)

**Decision:** in the home page's counts table, a section band is a `<td colspan>` carrying a `counts-<section>` id, and the `<tbody>` it opens carries `aria-labelledby` pointing at it. It was a `<th scope="rowgroup" colspan>` under an `s-<section>` id.

**Why: two defects, one of them on the live site.** First, axe reports `th-has-data-cells` on the whole table, because a header cell spanning every column heads no data cell — the markup claimed something it did not do. Second, the status wall ([D394](#d394--the-home-pages-stacked-chart-becomes-a-wall-of-one-square-per-entry-2026-12-25)) gives its six sections the same `s-` ids, so the home page served each of those ids twice, and `aria-labelledby` turned that latent duplicate into a reported one.

A breadcrumb's `index.html#s-networks` now lands on the wall, which is above the fold rather than inside the closed counts fold.

**It was fixed at the markup rather than hidden.** The finding had disappeared earlier only because the counts table moved into a closed `<details>`, which the maintainer rejected as concealment; the rule is now absent with the fold open or closed. Four markup shapes were measured against axe, and changing `scope` to `colgroup` does not clear it. `scope="rowgroup"` is in any case widely ignored by screen readers, so naming the rowgroup loses nothing and gains a name that is read.

**Cost:** `tests/test_table_cards_73.py` asks every `<td>` of a card table to carry a `data-label`, and the band names its group rather than holding a value under a column. The test's row pattern threw the `<tr>`'s own attributes away, so the exception it already contained for a `.section-row` had never fired; the pattern now captures them and the exception works. On a phone the band renders as before, since the label comes from `[data-label]::before`, which a cell without one does not get.

**Decided by:** the maintainer asked for the repair; the shape is an assistant default they have yet to see.

**Status: accepted on 25 December 2026, and applied on 27 December 2026 in the change that applies the v0.5.0 design.** It is listed under Unreleased in the changelog, published before it is cut as v0.5.0.

### D413 — The switch says how many columns the full table adds (2026-12-25)

**Decision:** the second button reads "Full table: N more columns", with N counted from that page's own folded headings. It is two on six pages, three on thirteen, and four on two — `cdn` and `rollup-proofs`.

**Why:** a reader cannot choose between two views when one of them is unnamed, and a generic label would be wrong on nearly every page, since the number is not the same twice running.

**A correction to the figures.** An earlier draft of this entry said three on fourteen pages and four on `rollup-proofs` alone. That count was taken before [D432](#d432--every-extra-column-is-marked-folded-where-it-is-built-2026-12-25) repaired `cdn`, whose fourth folded column was hidden by the stylesheet while its heading went unmarked; recounted from the built pages, the split is 6 / 13 / 2. Corrected 2026-12-25.

**Decided by:** the maintainer, on 25 December 2026.

**Status: accepted on 25 December 2026, and applied on 27 December 2026 in the change that applies the v0.5.0 design.** It is listed under Unreleased in the changelog, published before it is cut as v0.5.0.

### D414 — The filter hint says a match can sit in a folded column (2026-12-25)

**Decision:** the "Filter rows" hint reads: "Shows the rows whose text in the table holds every word typed, including the columns the list keeps in the panel. In the list a row can therefore match on a word that is not on screen until you open that row. The full texts are on the Search page."

**Why:** the filter matches `data-filter-text`, which is built from the whole row. Typing "ed25519" on Blockchains returns 26 rows whose matching words are in the panel, so without the sentence the result reads as a bug.

**Decided by:** the maintainer, on 25 December 2026.

**Status: accepted on 25 December 2026, and applied on 27 December 2026 in the change that applies the v0.5.0 design.** It is listed under Unreleased in the changelog, published before it is cut as v0.5.0.

**Status (2026-12-29):** the wording is superseded by [D463](#d463--on-phones-the-level-filters-fold-under-filter-by-level-the-filter-hint-is-one-sentence-and-stacks-keeps-both-keys-sign-2026-12-29), which keeps its meaning in one sentence.

### D463 — On phones the level filters fold under "Filter by level", the filter hint is one sentence, and Stacks keeps "Both keys sign" (2026-12-29)

**Decision:** below 40rem, the Blockchains filter bar's level groups (Accounts, Consensus, TLS transport) sit in a closed fold summarised "Filter by level". The "Show only" buttons stay visible, and every explanatory text about the layers and the TLS caveat stays in full.

- The fold is written open, and the stylesheet hides its summary above 40rem, so wider screens look as before. `site.js` closes it below 40rem, opens it if the address asks for one of its groups, and opens it again if the page grows wider. The whole bar is shown only by the script already, so the fold needs nothing more without it.
- The "Filter rows" hint, shared by every category, becomes one sentence: "Shows rows holding every word typed, details included; full texts are on the Search page." It keeps D414's meaning, that a match can sit in text that is not on screen.
- Below 40rem only, "Show only" and "Filter rows" sit beside their controls rather than above them, and the bar's own count line is hidden, since the "Filter rows" count beside it says the same thing.

**Why:** the improvement plan asks that a chain row start within two phone screens (plan #79 D37), and at 390 px the first row started at 1970 px against 1688. With the fold, the shorter hint, each filter control beside its label and one count line instead of two, it starts at 1647 px in Chromium, 1648 in Firefox and 1682 in WebKit. At 1280 px the bar is unchanged, and the row starts 22 px higher (1252 px in Chromium) because the hint is a line shorter.

**A review finding not applied (V1-3):** the verifier read Stacks' "Both keys sign" as holding for the first phase only, since its gloss says neither key can be removed and Stacks' post says only that users opt in "at first" by signing with both. The maintainer keeps the label, because the row's text already says that migration deadlines and limits on classical signatures are under discussion.

**Alternatives considered:** shortening the layer explanations, refused because they carry the TLS caveat; folding the whole filter bar, which would hide "Show only" too.

**Decided by:** the maintainer, on 29 December 2026 ("Fold level filters on phones", and keeping Stacks' label); the open-written fold and the hint's wording are assistant defaults within that choice.

### D415 — The chosen view lives in the address and nowhere else (2026-12-25)

**Decision:** `#full-table` on a category page opens the whole table, at load and on `hashchange`. Pressing a switch button writes or clears the fragment with `history.replaceState`. Nothing is stored: no `localStorage`, no `sessionStorage`, no cookie.

**Why:** a view a reader cannot reload into or send to someone is a view they have to find again every time. The address is the one place this site already keeps a choice (`#show-privacy`, `#q=…`), the fragment is never sent in a request, and the site keeps no browser state.

**`replaceState` rather than assigning the hash**, so the choice adds no step to the Back button and fires no `hashchange` for the row-address handler to answer. The load-time check and the `hashchange` branch both exist because a shared link opened in an already-loaded tab is a hashchange and not a load.

**Known limit:** a reader in the full table who then clicks a row replaces the fragment with that row's own address. The view stays as it is, and what they can share from then on is the row rather than the view; carrying both would need a second fragment, which a URL does not have.

**Alternatives considered:** `localStorage`, refused outright, and rightly: the site keeps no browser state.

**Decided by:** the maintainer, on 25 December 2026, with the storage ban restated as not negotiable.

**Status: accepted on 25 December 2026, and applied on 27 December 2026 in the change that applies the v0.5.0 design.** It is listed under Unreleased in the changelog, published before it is cut as v0.5.0.

### D423 — Refused: the home `<h1>` asks the question instead of naming the site (2026-12-25)

**Decision:** refused. The home page's `<h1>` keeps the site's name, "Post-quantum migration tracker". The proposal made it read "Who has published a post-quantum plan, and who has not", with the tab title staying the site name.

**Why the maintainer refused it:** a first-time visitor needs to be told they are in the right place, and the name is what a shared link's preview shows. The question costs nothing in the lead paragraph beneath it, where it already fits.

**Why this has an entry of its own:** [D396](#d396--refused-the-search-field-leaves-the-header-for-the-home-page-2026-12-25) bundled two changes, the search field leaving the header and this heading. Both were refused in the end, but **separately and for different reasons** — the field because searching from page nine would have needed a trip home first, the heading because a page should say what site it is.

The split is why this one got its own hearing instead of riding in on the other's refusal, and a later reader should not conclude that bundling made no difference. It did: without the split, a refusal reasoned entirely about a search field would have decided a heading too.

**Checked that nothing else moved with it:** the lead paragraph, the meta description, the `<title>` and the header's `aria-label` were all untouched by the proposal, so the refusal restores the heading and nothing beside it.

**Decided by:** the maintainer, on 25 December 2026.

### D432 — Every extra column is marked folded where it is built (2026-12-25)

**Decision:** `_in_panel` is applied inside `_extra_heading_list`, so every extra column's heading carries the class by construction. It was applied by the caller, and only one of the two callers did it.

**Why:** the list view hides a folded column's cells by `data-label` and its heading by `in-panel`, so the two have to name the same set. `COLUMNS_AFTER_NAME` did not pass through `_in_panel` while `COLUMNS_AFTER_LAYERS`, two lines below it, did — and the `cdn` page rendered a "Country (headquarters)" header over a column with no cells under it.

**Marking the heading where it is built means a new extra column cannot repeat the defect.** It also corrected a count: `cdn` folds four columns, not three, which [D413](#d413--the-switch-says-how-many-columns-the-full-table-adds-2026-12-25) now records.

**Alternatives considered:** dropping `Country (headquarters)` from the stylesheet's hide list, which would have kept the column in the list. Rejected, because the stylesheet names all seven folded columns deliberately, so leaving one out would make the design inconsistent with its own intent on one page.

**Decided by:** a seat found it; the team lead chose which side to repair it on.

**Note on the number:** this entry was drafted as D416, which another seat had already used the same day. It is D432 and nothing else changed.

**Status: accepted on 25 December 2026, and applied on 27 December 2026 in the change that applies the v0.5.0 design.** It is listed under Unreleased in the changelog, published before it is cut as v0.5.0.


### D453 — Each row says when it was checked, and the rows can be sorted by it (2026-12-28)

**Decision:** on every category page, a "Checked <date>" line sits under each row's name, from the row's `as_of`. A "Sort by" control above the table offers the built order (Rank on Blockchains, Name elsewhere), Name, and "Last checked, newest first".

- No table column is added: the line belongs to the row's heading, so it shows in the list, the full table and the phone's cards alike.
- The control is a native `<select>`, wired by `site.js` beside the filters and hidden without the script; with no script the rows keep the order the build wrote.
- "Data as of" and the sitemap's `<lastmod>` rule are unchanged.

**Why:** a row's age showed only inside its details, so a reader could not tell a row checked this week from one checked a month ago without opening it.

**Alternatives considered:** a "Last checked" column, refused because the tables are already wide; showing only rows older than 14 days.

**Decided by:** the maintainer, in the improvement plan's interview (plan #79 D10); placement on all categories and the control are assistant defaults the maintainer accepted (plan #79 D31).

### D454 — The top-ten list moves below the Blockchains table, folded (2026-12-28)

**Decision:** the Blockchains page's "ten best-ranked chains" list moves from above the table to right below it, inside a closed `<details>` fold. The Top 10 filter button above the table is unchanged.

**Why:** above the table, the list pushed the first chain row about a screen down on a phone, and the Top 10 button already shows the best-ranked rows in the table itself. Closed, the list costs one line under the rows.

**Alternatives considered:** keeping it above the table, collapsed; removing it.

**Decided by:** the maintainer, in the improvement plan's interview (plan #79 D13). This supersedes the scope note of [D397](#d397--a-category-page-puts-its-rows-before-its-figures-2026-12-25) that kept the list above the table; D397's order for the figures stands.

### D455 — Every Blockchains Accounts and Consensus cell carries a short line (2026-12-28)

**Decision:** every Accounts and Consensus cell on the Blockchains page carries a `short` line, whatever its length; `build.py --check` refuses one without it. The list view shows each cell's short line only; the full text, its references and dates stay in the row's details.

- For those two layers this supersedes the 25-word threshold of [D147](#d147--short-lines-on-long-cells-2026-12-14); every other layer and category keeps it.
- What a short line may hold is unchanged from D147: no new fact, no reference, every number in the cell.
- A None cell's short line keeps its searched date ("None found (searched 2026-12-14)").

**Why:** cells under the threshold showed their whole text in the list, so one row could run to several lines beside rows of one line, and the list could not be scanned.

**Alternatives considered:** clamping long cells with CSS, which hides words without saying so; leaving the lengths as they were.

**Decided by:** the maintainer, in the improvement plan's interview (plan #79 D14); the count and the supersession of D147 were settled in that plan's cold read. The 50 missing lines were written before this check landed.

## Privacy and security of the site

### D229 — The search field's words go in the fragment, and no security header is weakened (2026-12-18)

- **Decision:** the header's search field puts the typed words in the **fragment** of the Search page's address (`search.html#q=canton`), never in a query string, and it is an input and not a form. The Content Security Policy is unchanged: `form-action 'none'` stays, and no other directive was touched.
- **Why:** the Privacy page already promises, in so many words, that typed words "stay in the address bar only: the part after the `#` is never sent in a request, so this site's host never receives them and they appear in no log". A query string is sent in the request, so `?q=` would make that published sentence false and would put every reader's search words in the host's access log. The specification asked for `?q=`; the project's own promise settles it the other way, and the promise wins. [D96](#d96--privacy-by-construction-2026-12-09) is the hard rule behind it, and the fragment is already how the site keeps a filtered view linkable (`#show-<group>`).
- A form was therefore not the answer either: a GET form cannot write a fragment, it would need `form-action 'self'` in the policy, and on a page with no script it would send the words to the host **and** show no results, since the Search page needs the script to rank them. The field is an input whose Enter the script answers, which needs no change to the policy at all.
- **What it costs:** with JavaScript off the field is not drawn, so the fragment route cannot work there. That is not a loss: with the script off the Search page cannot search either, and the bar's own Search link still reaches the full list, which the page tells the reader to use their browser's find in page on.
- **Measured:** every one of the 65 pages carries the same policy, byte for byte, including `form-action 'none'`; no page holds a form; and a search for "dilithium" from the header sent no request containing the word, in Chromium, Firefox and WebKit.
- **Alternatives considered:** `?q=` with `form-action 'self'`, as the specification asked, which works without JavaScript — refused for the reason above; and `?q=` read by the script and rewritten to `#q=` on arrival, refused because the words reach the host before the script can run, which is the whole of the harm.
- **Decided by:** the maintainer, confirming an assistant proposal drawn from the project's own recorded rules. The specification asked for `?q=`, so this one deliberately departs from it, and the maintainer kept the fragment when the departure and its reason were put to them.

### D96 — Privacy by construction (2026-12-09)

- **Decision:** no cookies, no browser storage, no analytics, no comment section, no form, system fonts only and no request to another host. A Content Security Policy in every page blocks anything else. A Privacy page says that GitHub Pages logs visitors' IP addresses for security.
- **Decided by:** the maintainer asked for no cookies, GDPR compliance and no comment section; the technical rules were an assistant default, accepted. First plan, D2 and its hard rule.
- **Why:** the maintainer's request.
- **Status:** the CSP allows the site's own script since [D2](#d2--one-small-local-script-2026-12-10); browser storage allows one key since [D95](#d95--an-optional-theme-menu-2026-12-13). Dark mode, first automatic only, became a menu with [D95](#d95--an-optional-theme-menu-2026-12-13).

### D2 — One small local script (2026-12-10)

- **Decision:** one script served by the site does search and sorting. It makes no network request and stores nothing, every page works without it, and the CSP allows scripts from the site only.
- **Decided by:** the maintainer ("One small local script"). Plan D2.
- **Why:** search and sortable tables need JavaScript, and the site ran none before.
- **Alternatives considered:** no JavaScript at all.

### D40 — No new request from new pages (2026-12-11)

- **Decision:** every page added in version 3 is static HTML from the site's own files, with the CSP unchanged and the static-site check passing.
- **Decided by:** assistant default, accepted with the version 3 plan. Plan D40.
- **Why:** the hard rule of [D96](#d96--privacy-by-construction-2026-12-09).

## Build, tests and publishing


### D407 — The diagram source folder holds `.puml` only (2026-12-25)

**Decision:** `diagrams/bitcoin-pq-output-proposals.svg` is removed. `diagrams/` holds the PlantUML sources and `_style.iuml`; the rendered SVGs live in `static/diagrams/`, which the build copies into the site.

**Why: it was a second copy of a file nothing read.** It was byte-identical to `static/diagrams/bitcoin-pq-output-proposals.svg`, which is the one the pages load. `build.py` copies `static/` and never `diagrams/`, and `tests/test_diagrams.py` checks the source folder for each diagram's `.puml` and never for an SVG, so the file was served to nobody and checked by nothing — and would have gone stale the first time the diagram was redrawn.

**How it got there, and how not to repeat it.** `plantuml -tsvg <id>.puml` writes beside its source unless `-o` names another folder. The README's own recipe already says to render, add the font fallback and copy to `static/diagrams/`; rendering to a scratch folder with `-o` leaves nothing behind.

**Decided by:** a seat, as a default for the maintainer to accept or refuse. The file was moved to the Trash, not deleted.

### D308 — What the quantum chart admits: error-corrected, or distance 4 (2026-12-22)

**Decision:** a demonstrated result reaches the quantum page's chart only if its `code` cell begins
"error-corrected" or names a distance of **4 or more**. Distance 3 does not qualify, even though it
corrects one error.

**Why:** the bar is deliberately stricter than "not detection-only". A distance-2 code detects an error
and discards the shot, which is not a logical qubit doing work, and excluding it was the rule's first
purpose. But correcting one error is also not the claim the chart makes: it shows results that stand
as logical qubits, and the field's own convention treats distance 4 as the point where a run is
reported that way. Post-selection is not the test — two charted bars are already distance 4 with
post-selection, and discarding shots on a flagged preparation is an acceptance criterion, not a
weakness.

The case that raised it illustrates the rule rather than straining it. Quantinuum's December result is
Bring's ⟦30,8,3⟧ code, distance 3, and **its own paper says the goal was "not to demonstrate … break-even
performance over unencoded physical qubits"**. So it stays off the chart on its authors' words as well
as on the threshold, and the left-off note says which.

**Alternatives considered:** lowering the threshold to 3 to match the phrase "corrects at least one
error", which would admit that result against its own paper's disclaimer and require every other
distance-3 run to be re-checked; replacing distance with the break-even question itself, which is the
honest criterion the distance approximates but cannot be tested mechanically.

**Status:** this rule has been enforced since plan #73 by
`tests/test_quantum_page_73.py::test_a_demonstrated_count_corrects_errors_rather_than_only_detecting_them`,
whose comment cites
that plan's own D74. It was never in this log. Recording it does not change behaviour; it gives the next
reader a decision to point at instead of a test docstring. Decided by the maintainer on a seat's finding.

### D309 — A decision reference says which log it means (2026-12-22)

**Decision:** in tests, data and prose, a reference to this log is written **`log D<n>`**. A plan's own
decision keeps its plan name — `pq-plan73#D74`, `pq-roadmap-site-v3#D29`. A bare `#D<n>` is not used,
because it reads as this log and usually is not.

**Why:** the two numbering spaces overlap and collide silently. An audit of the test suite on 22 December
found 69 distinct `#D<n>` citations, of which most are plan-local; for many of them this log holds an
entry with the same number about something entirely different. `pq-plan73#D74` is the quantum chart's
admission rule, while `log D74` is what counts as a "component" in the Planned criterion — and a seat
reading the first reported it as the second, in good faith, because the bare form gives no way to tell.

Seven cited numbers have no entry in this log at all. That is expected rather than wrong: they are plan
decisions that were never site decisions. The defect is the notation, not the absence.

**Alternatives considered:** renumbering one space, which would break every existing citation; leaving it,
which keeps a trap that has already caught one reader.

**Status:** the tests mostly already carry the plan prefix, so this records existing good practice and
names the exception. Fixing the bare citations is not urgent and is not required by this entry.

### D97 — A Python standard-library generator, docs/ committed (2026-12-09)

- **Decision:** `build.py`, using only the Python standard library, turns the JSON data into `docs/`, which is committed. GitHub Pages serves `docs/` from `main`. No Jekyll, no Node, no GitHub Actions.
- **Decided by:** the maintainer. First plan, D1.
- **Why:** not recorded beyond the choice. The plan's guide notes no framework and no build toolchain beyond the standard library.
- **Alternatives considered:** Jekyll, as on the author's blog; a generator run by GitHub Actions.

### D98 — Hosting, and outward actions confirmed one by one (2026-12-09)

- **Decision:** a new GitHub repository, with Pages from `main` and the `/docs` folder. Creating the repository and each push are confirmed separately by the maintainer.
- **Decided by:** assistant default, accepted. First plan, D14.
- **Why:** creating a repository and pushing are outward actions.

### D99 — The data contract (2026-12-09)

- **Decision:** per-category data and reference files with id prefixes, a closed list of level values, `[[ref]]` and `{{term}}` markers in the text, and one loader that validates everything; pages never read the JSON themselves.
- **Decided by:** assistant default, accepted. First plan, D17.
- **Why:** one entry point to the data keeps every page consistent, and the build can refuse a broken reference.

### D100 — Freshness and how to update (2026-12-09)

- **Decision:** every entry has an "as of" date, the site shows its snapshot date, and the README has a "How to update" section, rewritten later with where each kind of project publishes.
- **Decided by:** assistant default, accepted. First plan, D11; plan D17 for the rewrite.
- **Why:** the maintainer edits one data file and rebuilds, and every page that shows it changes.

### D101 — How the site is tested (2026-12-09)

- **Decision:** `build.py --check`, a unit test suite, a headless check of every page at phone and desktop widths, and a walk of every page in a real browser (the "?" popovers, the keyboard, a phone width, no request to another host). External links are checked on demand only.
- **Decided by:** the maintainer asked for local tests and a browser walk; the list was an assistant default, accepted. First plan, D12.
- **Why:** the maintainer's request to test the site locally.

### D102 — Drafts stay out of git (2026-12-09)

- **Decision:** the `draft/` folder (internal drafts and working notes) is ignored by git.
- **Decided by:** assistant default, accepted. First plan, D18.
- **Why:** those drafts were written for an internal audience and are not meant for the public repository.

### D19 — docs/ rebuilt as the last commit before a push (2026-12-10)

- **Decision:** `docs/` is rebuilt as a single commit, the last one before each push the maintainer approves, not after each data fix.
- **Decided by:** assistant default, accepted. Plan D19; first plan, D21 and D26.
- **Why:** one rebuild per push keeps the published site in step with the data and avoids intermediate builds.

### D103 — Ranks built locally, published only inside docs/ (2026-12-10)

- **Decision:** the rank file is read locally at build time and the ranks are committed only inside the built `docs/`. The build stops rather than drop the ranks silently.
- **Decided by:** the maintainer pointed out the constraint; the design followed it.
- **Why:** the maintainer: "the result of the ranking should be present in the html /docs page before the build". GitHub Pages publishes the committed `docs/` and runs no build, so it cannot call any API.

### D104 — This decision log (2026-12-13)

- **Decision:** every important decision is recorded in `decisions/DECISIONS.md`, in the same change that applies it. The folder is committed but not published: GitHub Pages serves only `docs/`. The rule is in `CLAUDE.md` at the root of the repository.
- **Decided by:** the maintainer.
- **Why:** to keep every important decision or choice, and why, with the project.

### D115 — A sitemap for search engines, written by the build (2026-12-13)

- **Decision:** the build writes `docs/sitemap.xml`, with one entry per HTML page at its public address, `https://rya-sge.github.io/post-quantum-migration/`. The output checks fail when the sitemap misses a built page, lists one twice, or lists a page that was not built. `CLAUDE.md` tells contributors to rebuild when a page is added, removed or updated.
- `<lastmod>` comes only from the data: a category page takes the newest `as_of` of the category and its rows. Pages without such a date get no `<lastmod>`, rather than the build date.
- No `robots.txt` was shipped at first: search engines read it only at the root of a host, and this site is served from a folder of `rya-sge.github.io`, so the sitemap has to be submitted to the search engines' webmaster tools instead.
  - **Superseded on 2026-12-17 by [D200](#d200--a-robotstxt-is-shipped-even-though-crawlers-read-it-only-at-a-hosts-root-2026-12-17):** the maintainer asked for one anyway, and `docs/robots.txt` now ships, naming the sitemap.
- **Decided by:** the maintainer asked for a sitemap for search engines and for the `CLAUDE.md` rule. Generating it in the build, the check, the `<lastmod>` rule and leaving out `robots.txt` are assistant defaults.
- **Why:** a sitemap kept by hand drifts from the pages; one written by the build cannot. Search engines ignore `<lastmod>` once it proves unreliable, and a build date would change on every rebuild even when nothing on the page changed.
- **Alternatives considered:**
  - a hand-kept sitemap, checked by a test;
  - `<lastmod>` from the build date, or from the last git commit that touched the page;
  - a `robots.txt` in `docs/`, which search engines would not read there.

### D121 — The MPC gap test checks the gap's words, not the levels (2026-12-13)

- **Decision:** the test of the MPC gap no longer asserts that no MPC row has its infrastructure cell at live or in production. It still checks the gap's count and that the gap names every MPC row.
- **Decided by:** the maintainer, when Utila's and Liminal's rows made the old assertion fail.
- **Why:** those two vendors have live post-quantum parts (key exchange on an API, a recovery kit), yet neither runs a post-quantum threshold protocol, which is what the gap says. The gap sentence now says what is live for each.

### D231 — The Glossary's no-script test reads the page's content, not the whole document (2026-12-18)

- **Decision:** `test_glossary_73.FilterTest.test_without_the_script_the_box_is_absent_and_the_page_complete` looks for the filter box inside the Glossary page's `<main>`, and also refuses any `<input>` there at all, instead of searching the whole document for three strings.
- **Why:** one of those strings was `type="search"`, and from [D228](#d228--a-search-field-in-the-header-of-every-page-2026-12-18) the header of every page carries the site's own search field, which is a `type="search"` input. Searching the document reported the Glossary's filter box present because another part of the page has an input. Scoped to the content, the check is **stricter** than the three strings were — no input reaches the content, whatever its type and whatever it is called — so nothing the test promised is given up.
- **Alternatives considered:** dropping the `type="search"` string and keeping the other two, refused because it would stop catching a filter box rendered with no class; and leaving the test red, refused because the suite is the project's own gate.
- **Decided by:** an assistant default, awaiting the maintainer's confirmation. This is the one existing assertion the change touches; it is recorded here because the project's rule is that a test choice is a decision.

### D232 — Browser acceptance tests live in the repository, as `tests/pw/` (2026-12-18)

- **Decision:** the browser-level tests of a feature are committed, as Playwright specs under `tests/pw/`, beside the Python suite rather than inside it. The first one is `tests/pw/header-search.spec.mjs`, the six acceptance tests of [D228](#d228--a-search-field-in-the-header-of-every-page-2026-12-18). They are run against a built `docs/` served locally, with no network.
- **Why:** [D101](#d101--how-the-site-is-tested-2026-12-09) already asks for a headless check of every page and a walk in a real browser, and until now the browser runs left nothing behind: what was measured had to be measured again from memory. A spec in the repository is re-runnable by anyone, and a later change that breaks the field in one engine fails a test instead of a reader's day.
- The Python suite is unaffected: `unittest discover` looks for `test*.py`, so the folder is passed over. It was run to confirm that, not assumed.
- **Alternatives considered:** keeping the browser checks outside the repository, as every earlier run did, refused for the reason above; and rewriting them as Python with a driver, refused because the project runs the browsers through a container it does not control from Python.
- The same rule reaches a tool this run leaned on. The contents-list script of [D184](#d184--the-decision-logs-contents-list-is-regenerated-after-each-entry-2026-12-15) checks that every line in the list points at a heading that exists, and reports nothing else. It is silent on a number that was skipped, a number used twice, and a heading with no blank line between it and the text above. The count it prints is not a count of decisions either: it counts the log's theme headings along with them.
- Its "all links verified" line was printed over exactly such a seam, when [D228](#d228--a-search-field-in-the-header-of-every-page-2026-12-18) was first written against the entry before it, and it is printed over the sixteen headings from D147 to D162 that sit against their own first bullet. It is silent on a cross-reference inside an entry's body as well, and that is where this run's three broken links lived: the number existed, so the link looked right, and nothing resolved it to a title. Three citations in [D228](#d228--a-search-field-in-the-header-of-every-page-2026-12-18) and [D233](#d233--the-categories-panel-ends-with-a-row-out-to-the-whole-table-2026-12-18) named real numbers under headings that were invented, and the script reported the list verified over all three.
- So after the list is regenerated the seam is read, the numbers are counted, and every body citation is resolved to the title it claims, rather than taken from the tool's success message.
- **Decided by:** an assistant default, awaiting the maintainer's confirmation.

### D254 — A conflict under `docs/` is resolved by rebuilding, never by hand (2026-12-18)

- **Decision:** when a merge conflicts under `docs/`, the conflict is never resolved by editing the page or by taking one side. Merge the sources under `data/`, `content/` and `pqsite/`, re-run `build.py`, and commit whatever it writes. Where a conflict spans both sources and built pages, resolve the sources first and let the build settle the pages.
- **Why the obvious check does not help.** `build.py --check` validates the data, and the sitemap check compares the sitemap against the list of pages the build just wrote. **Neither compares a built page with what the data would produce.** `sitemap_xml(site, pages)` only ever learns which files exist. A hand-resolved `docs/chains.html` keeps its filename, so both checks pass and nothing flags it.
- **This has happened.** During a merge on 18 December a rebuild picked up another worktree's uncommitted data, and the staged page cited a reference the staged data did not define. **`build.py --check` and the sitemap check both passed.** So the rule is not a precaution against something imagined.
- **The check that does work:** build into a separate directory and `diff -rq` it against `docs/`. No differences means `docs/` is exactly what the sources produce. Run it before committing a merge, and make sure no other worktree has uncommitted data when you do.
- **Why it gets its own entry.** The rebuild-and-diff method is recorded in [D241](#d241--the-overview-charts-numbers-filter-the-table-under-it-2026-12-18) as a bullet about that change, and someone meeting a merge conflict is not reading the entry about the chart filter.
- **The companion rule:** [D253](#d253--a-dated-absence-may-not-be-republished-without-re-checking-it-2026-12-18) takes the same mid-merge case as its evidence and forbids republishing a dated absence without re-checking it. That entry says what must not be republished; this one says how the page carrying it is produced. **A hand-resolved page is one of the ways a stale absence reaches a reader**, so the two cover one failure from each end.
- **Decided by:** an assistant default that the maintainer accepted, on a finding verified twice independently in `pqsite/render/sitemap.py` that the sitemap check cannot catch it.

### D325 — What a version of this project is, and what earns a changelog entry (2026-12-22)

- **Decision:** the project keeps a `CHANGELOG.md`, whose first version is 0.1.0 dated 22 December 2026, and reads semantic versioning as follows. MAJOR: a published address stops working, or a level stops meaning what it meant. MINOR: the site covers something it did not cover. PATCH: the site's answer about something it already covers changed.
- **The test, in one line:** does the change add something to count, or change the answer of something already counted? Something added is MINOR; a changed answer is PATCH.
- **Why a level move is only a PATCH.** It is the most interesting thing that happens here, and it still breaks nothing: no bookmark, no link, no published quotation. The version number ranks what a change breaks, and the entry itself carries the interest.
- **Why MAJOR is about addresses and levels.** The project is not software anyone installs, so it has no API and no storage layout to break. What it does have is published URLs and a nine-level scale that readers are invited to cite with an access date, and those are the only things a change can take away from someone.
- **What earns an entry:** a level that moved; a row, category, layer, column, page or lesson added or removed; a published figure a reader could quote; or a rule the site states about itself.
- **What earns none:** a refreshed `as_of` or search date on a row whose levels and figures are unchanged, because the row already shows its own date; a source added to or swapped on an otherwise unchanged cell; a rewording that claims the same thing; and styling, accessibility, tests and refactoring that leave every claim identical.
- **Why that threshold.** The data moves far more often than the program, and several seats append to it daily. An entry per edit would produce a file nobody reads, which is the same as having no changelog at all.
- **One file, one list, for both audiences.** Each release lists the data first and the machinery last, so a reader who follows the subject stops where `Build` begins. Splitting the reader's changelog from the rebuilder's would create two documents that can disagree, for a saving of two bullets a release.
- **`Changed` is not `Fixed`.** `Changed` means the subject moved and the site now follows its new sources; what it said before was right when it was written. `Fixed` means the site was wrong, so the entry states the old claim as well as the new one. This mirrors the rule this log took the same day, that a decision which changed is superseded while a factual error inside an entry is rewritten clean: a claim that changed is not a claim that was wrong, and a reader needs to know which happened.
- **0.1.0 covers the whole history**, not a recent window: the first commit is 9 December 2026, so there are fourteen days to cover and no earlier release to date from. It is written as an inventory of what the site contains, because every later entry is read against it.
- **Why 0.x and not 1.0.0:** the scale and the page set are still settling, so a change the MAJOR rule describes may still arrive in a MINOR release. The first 1.0.0 is the promise that it will not.
- **Alternatives considered:** MAJOR left undefined and versions kept at `0.x` with no criterion, rejected because this project does have an interface to break, namely its addresses and its scale; numbering by release cadence instead of content, so that a weekly cut is a MINOR and a correction a PATCH, left to the maintainer as an open point.
- **Two points left to the maintainer**, neither decided here: whether a seat must write its changelog line in the same change as the data, as a rule in `CLAUDE.md` beside the decision-log rule — without it the entries will not be written; and whether a level entry should carry its reference id, or rely on the row it names, which is written in the same change and already cites its sources.
- **Decided by:** an assistant default, proposed for the maintainer's approval, on their request for a changelog starting at 0.1.0 and for future changes to be shown in it.

### D339 — What each check can see, written down because three of them were confused in one day (2026-12-23)

**Decision:** `CLAUDE.md` now states what the three checks on this repository can and cannot see, and which
one a given change needs. A change that alters what a page renders is verified by building it and reading the
page. The full suite reports green before staging, not while staging. And every file under `data/` is scanned
for duplicate JSON keys before a commit.

**Why:** each rule was earned the same day, by a defect that the check being relied on could not see.

- **`build.py --check` validates data, not rendered output.** A transport column passed it with zero errors
  and failed the build: the overview chart drew the level `not-recorded`, which that page's legend does not
  key. The seat that designed it had reported that no renderer change was needed.
- **Reading the diff is not reading the page.** Three cells opened "OP Labs replaced that roadmap on
  16 Dec 2026" after the sentence introducing the January roadmap had been removed, so "that roadmap"
  referred to nothing. Valid JSON, valid data, every sentence fine alone, and nonsense to a reader.
- **Targeted suites are not the suite.** A commit landed red because its targeted modules were green. The two
  tests that caught it were a hardcoded gap count and a check that reads the built pages — neither in a file
  the change touched.
- **A run that overlaps a landing is unreliable in both directions.** Of four failures in one such run, two
  were real and two were writes in flight. A later run went green on stale data in a tree where a real
  failure existed. So a failure list from such a run cannot be partitioned by who owns the test.
- **A duplicate JSON key is parseable and wrong.** A stale `"level": "none"` above a `"level": "testing"`
  reached a commit; Python keeps the last, so no page was wrong, but a parser taking the first would read
  that chain as having no plan. It happened twice that day and was caught once.

**Alternatives considered:** leaving all three as practice rather than written rules, rejected because each
had just been violated by someone who knew the project well; and writing only the build-and-read rule, which
the maintainer considered and declined in favour of all three.

**Decided by:** the maintainer, from three options an assistant proposed.

### D344 — The changelog's one-line test governs, and its four conditions are instances of it (2026-12-23)

**Decision:** `CHANGELOG.md`'s four earning conditions are examples of its one-line test, not a closed list
that overrides it. Where a change satisfies "would a reader who has already read the page read it
differently?" but matches none of the four, an entry is written. This reads
[D325](#d325--what-a-version-of-this-project-is-and-what-earns-a-changelog-entry-2026-12-22) rather than
replacing it.

**Why it had to be settled:** a cell whose described mechanism had ceased to exist moved no level, no
published figure and no rule the site states about itself, so on a closed-list reading it earned nothing —
while being the most material change a row can undergo short of a level move. Two seats had already reached
the closed-list reading independently the same day, correctly for the cases in front of them, which is how a
reasonable rule produces an unreasonable answer at its edge.

**The exclusion it turns on is narrower than it looks.** "The wording of a cell that claims the same thing
in other words" earns nothing — but a cell that named a live proof system and now says that system was
removed does not claim the same thing. The test is whether the claim changed, not whether the level did.

**It is `Changed` and not `Fixed` here, and the dates are what decide that.** The published row's `as_of`
was 13 December and upstream removed the mechanism on 14 December, so the site was right when it published
and the subject moved the next day — D325's definition of `Changed` exactly. A later seat facing the same
shape must check the publication date rather than assume: had the row been published after the removal, the
same words would have earned `Fixed` and would have had to state the old claim.

**A pinned citation can hide a retirement, and did.** The row was re-searched on 22 December and still
restated the mechanism in the present tense, because the citation is pinned at a commit where the document
still exists and resolves cleanly. Nothing about opening that reference reveals that `main` no longer has
the file. So a re-search of a row whose sources are pinned has to look at the project's current tree, not
only at the pins — which is the practical counterpart of
[D253](#d253--a-dated-absence-may-not-be-republished-without-re-checking-it-2026-12-18) for sources rather
than absences. That re-statement was never released, so it does not make this entry a `Fixed`.

**Alternatives considered:** adding a fifth earning condition for "a cell whose subject ceased to exist",
rejected because the one-line test already covers it and a fifth condition invites a sixth; and leaving the
case unwritten, rejected because the next seat would re-derive the closed-list reading and omit the entry.

**Decided by:** the orchestrator, on an assistant's flag that the two readings disagreed for this change.

### D354 — A superseded figure on a published page earns a patch release, not a wait (2026-12-23)

**Decision:** when a published row is found to carry a figure or a settled fact that its source has since
revised, the update is cut as a patch release at once, rather than held for the next planned release.
`0.2.1` was cut the same day as `0.2.0` for seven such statements across the Ethereum row, the Besu row and
the validator registration diagram.

**Why:** the maintainer decided it. A superseded figure is not new scope, and holding it leaves the site
asserting something its own source no longer says. `CHANGELOG.md` already allows this: while the version is
`0.x`, a change the MAJOR rule describes may arrive in a MINOR release, so a patch is within the scale the
file states. It is also PATCH on
[D325](#d325--what-a-version-of-this-project-is-and-what-earns-a-changelog-entry-2026-12-22)'s own
definition, "the site's answer about something it already covers changed".

**What moved.** EIP-8141 revised every leanSPHINCS parameter in one commit on 20 December 2026: the public
key from 36 to 40 bytes, the signature from 5,646 to 6,772, the verifier from 21,200 to 23,500 gas, the
signing limit from 340,000 to at most 130,687 requests for a standard key, and the claim key from the
Keccak-256 hash of the public key to the key itself. The same revision carried the leanXMSS registration key
from 36 to 40 bytes, which reached the Besu row and the diagram. Separately, All Core Devs Consensus #194
made PQ Orbit Izar's lead change on 22 December, settling a choice the cell recorded as open.

**These were `Changed`, not `Fixed`, and the EIP's history is what decides it.** Each figure was correct
when written, and the cells carried their own date of 11 December, which is what the specification said
then. The site was right when it published and the subject moved nine days later: exactly the distinction
D325 draws. Two consequences follow. The entries do not state the old claim, because a claim that changed is
not a claim that was wrong. And the reference whose title records "LEANSPHINCS_VERIFIER stays at 21,200 gas"
is left as it stands, because it reports the commit it cites accurately, even though the cell beside it now
says 23,500.

**How it was found, and what no check could see.** A seat writing a LinkedIn post from the row was told to
verify every figure at its source rather than trust the row, and found the first of them. No check on this
repository could have: `build.py --check` validates shape, and every one of these figures was internally
consistent and correctly dated. Only a comparison against the upstream document at its current head finds a
figure whose source has moved, which is the same lesson as
[D253](#d253--a-dated-absence-may-not-be-republished-without-re-checking-it-2026-12-18) for absences.

**A dated cell is not a defence once the row is republished.** The cells said "as of 2026-12-11" and the
row's `as_of` said 22 December, so a reader met nine-day-old parameters presented as current. An internal
date-stamp records when a figure was read; it does not stop the row asserting it today.

**Alternatives considered:** folding the updates into `0.3.0` without a version, rejected because the release
history would then hold no record of the correction; and holding them until `0.3.0` closed, rejected by the
maintainer because the superseded figures would stay published meanwhile.

**Decided by:** the maintainer, in interview mode, choosing a patch release over both alternatives.

*Correction, 2026-12-23: this entry first called the figures wrong rather than superseded, and classed the
changelog entries as `Fixed`. The assistant had checked the figures against the current EIP only, not
against its history, and put that framing to the maintainer in the question that settled the release. The
EIP's git history shows every figure was accurate when written and revised on 20 December, so the entry and
the changelog now read `Changed`.*

### D355 — A row's summary is not a source, and a row that contradicts itself is fixed at once (2026-12-23)

**Decision:** the Bitcoin accounts summary is corrected to agree with the row's own details, and the correction ships as `0.2.2` rather than waiting for `0.3.0`.

Two rules follow from it.

- **When a row's summary and its details disagree, the details govern.** The summary is the compressed form; the details carry the sources. So the summary is rewritten to match, and the details are not trimmed to match the summary.
- **A row's summary field is not a source for anything written from the row.** Work built on a row — a draft, a brief, a slide, a post — quotes the details and the references, and treats the summary as a pointer to them.

**What was wrong:** the summary said the Waystone output's prefix byte selects "secp256k1, P-521 or SHRINCS keys and hybrids of them", which offers a standalone secp256k1 option the design does not have.

Three passages in the same row say the opposite: the details entry for the 17 December revision, the diagram caption and the diagram description. The details also say why it matters, which is that having no standalone secp256k1 is what makes an address in the new output safe against a weakened secp256k1.

So the summary did not merely differ from the details. It removed the property that makes the design worth describing.

**Why this earns a patch, under D344's one-line test:** a reader who had read the row would read it differently, because the row told them the new output can be secured by the curve it is meant to replace.

**How it was found, and what no check could see:** it surfaced while a carousel was being built from the row, when the figures were recomputed from the data instead of copied from the page.

Nothing in `build.py --check` compares a row's summary against its own details, and no test reads the two together, so a row that contradicts itself passes every check the project has. Both statements reached the built page, about 17,000 characters apart, with the summary as the row's opening line — so a reader met the unsupported claim first and the correction only after scrolling the whole row.

**The propagation is the reason for the second rule.** The summary was copied into the brief for a draft written from this row, and from there into the draft, where it was caught only because the writer checked the claim at its source and refused it.

A reader of that draft also reported stopping longest on the sentence that carried it. A claim that contradicts the row it came from reads as confused prose, so the symptom appears as a writing problem and the cause sits in the data.

**Alternatives considered:** correcting the summary and holding it for `0.3.0`, rejected by the maintainer because a self-contradicting row would stay published meanwhile; re-reading the Waystone thread before changing anything, rejected because the row's own details and both diagram fields already agree against the summary, and the correction does not depend on which wording the thread uses; and treating it as an ordinary wording fix with no entry, rejected because it changes what the row claims.

**Status:** the source has not been re-read. The finding is that the row disagrees with itself and that three of its four passages agree; confirming the design against the Waystone thread is queued for `0.3.0`.

**Decided by:** the maintainer, in interview mode, choosing the patch release and asking that the propagation be recorded.

### D361 — A row's `params` takes no glossary marker, and no check can see the braces (2026-12-23)

**Decision:** `params` is plain text. A `{{term}}` marker written there is not expanded, and it reaches the published page as literal braces.

**Why it is recorded rather than fixed:** no row on the site had ever put a marker in `params`, so the field's plain-text nature was a convention nobody had written down. Six new oracle rows put markers there and `build.py --check` reported zero errors on all six.

**What caught it was reading the built page**, which is the rule this repository already has for a change that alters what a page renders. Nothing else would have: the data is valid, the markers resolve to real glossary terms, and every sentence reads correctly in the source.

**The fix was to strip the markers**, not to teach the field to expand them. The other columns that do expand markers are prose; `params` is a dense parameter line, and six tooltips in one cell would be noise.

**Alternatives considered:** making the renderer expand markers in `params`, which would change a column on every category page and is a design change, not a defect fix; making `--check` reject a marker in a field that does not expand it, which is worth doing and is left to the maintainer as a separate change.

**Decided by:** a seat that introduced the defect and found it by reading the page, as an assistant default.

### D379 — A version is written `v0.3.0`, in the file and on the page (2026-12-24)

**Decision:** every version a reader meets carries a leading `v`. A release heading in `CHANGELOG.md` is
`## [v0.3.0] - 2026-12-24`, and the changelog page renders "v0.3.0 — 24 December 2026". The build refuses a
heading without the `v`, so the file cannot drift into two ways of writing the same release.

**Why in the heading and not only in the rendered output:** `CHANGELOG.md` is itself read, on GitHub, by anyone
who opens the repository. Putting the `v` only in the renderer would have given the same release two spellings,
one per surface, which is the drift this project keeps finding in other forms.

**Keep a Changelog is intact.** Its own examples write `## [1.1.1] - 2023-03-05`, so the `v` is a departure from
the example and not from the format: the heading keeps the `## [version] - date` shape the specification
describes, and the bracket is still a bracket. Nothing else in the file was reformatted.

**The parser keeps the bare number.** `RELEASE_HEADING` captures `0.3.0` out of `[v0.3.0]`, so `release.version`
is still the semantic version the Versioning rules reason about and the anchor is still `v0-3-0`, which it already
was. The `v` is presentation, and the one place it is added is the heading a reader sees.

**It earns no changelog entry.** The file's own test is whether a reader who has already read the page would read
it differently, and "v0.1.0" says exactly what "0.1.0" said. The Versioning section of the file gained a sentence
stating the convention, so the next seat writing a release heading knows the form.

**Alternatives considered:** the `v` in the rendered page only, with `CHANGELOG.md` left as it was (refused
above); accepting both forms in the parser so old headings keep working (refused: five headings is a one-line
change, and a parser that accepts two spellings guarantees both will appear); and a `v` on the Versioning rules'
own `0.x` and `1.0.0`, which name the scheme rather than a release of this site and are left alone.

**Decided by:** the maintainer ("I would like to add a v before the version (v0.1.0, v0.2.0)"). Where the `v`
lives, the refusal of the bare form and the no-entry judgement are assistant defaults under that instruction.

### D408 — Each release names the commit it shipped at (2026-12-25)

**Decision:** a numbered release in `CHANGELOG.md` carries a line reading `Commit: <hash>` between its version
heading and its first `### <change type>` heading, so the release's commit is stated before its entries. The
changelog page renders it under the release heading, above the change types. The parser learned the line, and
refuses it anywhere else.

**Why:** a release of this project is a state of the data, not a package anyone installs, so the only way a
reader can reach the pages a release describes is the commit it was cut at. The repository carries no tags, which
leaves the commit message as the sole record of where a version ended, readable only to someone already in the
log.

**Why the parser had to change with the file.** `pqsite/render/changelog.py` refused any text between a release
heading and its first change type, so the line the maintainer asked for would have failed the build. `build.py
--check` validates the data and never reads `CHANGELOG.md`, so nothing short of a build would have caught it.

**The four release hashes were verified, not copied:** each was confirmed as the commit that introduced its own
release heading, with `git log -S` on `CHANGELOG.md`. v0.3.0 is `946aeaa`, v0.2.2 `19e4084`, v0.2.1 `2829f48` and
v0.2.0 `a022826`. v0.1.0's is of another kind and is settled in D411.

**v0.1.0 names a state and not a cut, and D411 settles which commit that is.** No commit released v0.1.0: the
changelog was written on the evening of 22 December, as the record of the day it describes. Its line names the
last commit of that day and says so after the hash, so it is not read as the four release commits above it.

**It earns a changelog entry.** The file's own test is whether a reader who has already read the page would read
it differently, and a release that now states where it was cut answers a question the page could not answer
before. The Versioning section of the file gained a paragraph stating the convention, so the next seat cutting a
release knows the form.

**Alternatives considered:** the line after the entries, as a footer per release (refused: the maintainer asked
for it before them, and a reader who wants to check a claim wants the commit before reading the claims); a
`Commit` entry under a `Build` change type (refused: it is metadata about the release, not a change the release
made); and git tags instead of a line in the file (a larger change, and the file is what the page renders, so the
page would still have shown nothing).

**Decided by:** the maintainer ("each release carries the commit it shipped at"). The parser and page changes,
the verification method and the entry judgement are assistant defaults under that instruction.

### D409 — The unreleased section carries no commit (2026-12-25)

**Decision:** `## Unreleased` is written without a `Commit:` line, and the parser refuses one there by name.

**Why:** the commit that will close the section does not exist while the section is open. A head commit written
in its place would be wrong at the next landing, and this tree has several seats landing in an afternoon.

**Why refused rather than merely omitted:** a convention nothing enforces is a convention the next seat breaks,
and the entries under "Since the last version" are already on the site, so a wrong commit there would be the one
a reader checking a live claim would follow.

**Alternatives considered:** a line naming the head at build time (refused above); and silence in the parser,
accepting the line and rendering it (refused: it would publish a hash that is already stale).

**Decided by:** an assistant default, derived from the maintainer's instruction rather than asked.

### D410 — The commit is the short hash, as plain text and not a link (2026-12-25)

**Decision:** the hash is written in the short form the repository's own logs use, seven hex digits, and the page
renders it as text inside `<code>` with no link to any host. The parser accepts 7 to 40 lower-case hex digits, so
a release may write a longer hash without a change.

**Why the short form:** it is what `git log` prints and what a reader types into `git show`, and this repository
is far from the size at which seven digits stop being unique. A full forty-digit hash on the page would be a
string nobody reads and nobody retypes.

**Why no link:** the maintainer asked for a line reading `Commit: <hash>`, so plain text is the faithful reading
and a link is an addition. It also keeps the changelog page free of a second host in its markup, and the entries
themselves already refuse links for the same reason.

**A link was put to the maintainer and refused**, so this is settled rather than pending, and nobody should
reopen it as an oversight. The reasons given: the changelog page is already dense with links, a reader who wants
the commit can paste the hash, and the repository is linked from the footer of every page.

**Alternatives considered:** a link to the commit on GitHub, which is where the repository is published (refused
by the maintainer, above); and the full hash, for a repository that outlives the short form (refused above, and
the parser accepts one if it is ever needed).

**Decided by:** the short form and the plain text were assistant defaults under the maintainer's instruction; the
refusal of a link is the maintainer's own, asked and answered on 2026-12-25.

### D411 — v0.1.0 names the last commit of 22 December, and its line says that is a state and not a cut (2026-12-25)

**Decision:** v0.1.0's line reads `Commit: 8a9cc5a`, followed by a clause saying that this is the state the
release records rather than a commit that cut it. The maintainer chose the state-of-the-day commit over the
commit that recorded the version, and over leaving the line out. The parser accepts an em-dash clause after a
hash for exactly this, and the page renders it.

**Why the clause, and why on the line itself:** four of the five hashes are release commits and this one is not,
so five identical lines would have claimed that v0.1.0 was cut as a release. The changelog page renders only from
`## Unreleased` down, so a sentence in the file's preamble would never reach a reader of the site, and a note in
this log would be found only by someone already looking for it.

**Which commit ends 22 December needed checking, because the two dates disagree.** The history was rebased: the
nineteen commits authored on the evening of 22 December carry committer dates of 2026-12-23 at 11:04. By
committer date the day ends at `096ca2e` (16:11); by author date, which records when the work was done and which
the rebase preserved, it ends at `8a9cc5a` (19:39). The error comes from `git log --since/--until`, which filter
on committer date unless told otherwise.

**The test used on the other four hashes could not be applied to `096ca2e` at all.** Each of those was confirmed
as the commit that introduced its own release heading, with `git log -S` on `CHANGELOG.md`; `096ca2e` does not
touch that file in any way. That is itself the point — it is not a release commit — but it also means no
heading-based check could have caught or confirmed it, which is why the build below is the test that settles it.

**The build settles it, because it asks what the release says about itself rather than what a date says.**
v0.1.0's own Summary says the site "publishes 69 static pages": building `096ca2e` writes 68 pages and 1,900
references, and building `8a9cc5a` writes 69 and 1,921. The single page that differs is `changelog.html`, so
`096ca2e` is a tree in which the page carrying this release does not yet exist, and a reader checking the
release's own figure against it would find the site one page short.

**v0.1.0 was not recorded retroactively, which is why a state exists to name.** `5e7f6b5`, the commit that created
the file, is authored 2026-12-22 at 19:37, two minutes before `8a9cc5a`. The release is dated the day it was
written, so "the state that release records" and "the last commit of that day" name the same tree.

**One figure in that Summary was out by one, and D427 corrects it.** It said 1,922 sources where the named commit
builds 1,921 references. Correcting a published figure is its own change with its own entry, not a side effect of
adding a line, so it was put to the maintainer and settled separately.

**Alternatives considered:** `096ca2e`, the last commit by committer date (refused above: its tree is 68 pages
against the release's own 69); `5e7f6b5`, the commit that created the changelog (not chosen: it is the record
being made rather than the state recorded, and it is one prose edit short of the day's end); leaving v0.1.0
without a line, as it stood before this ruling (refused by the maintainer); and a clause in the file's preamble
only, or a footnote, in place of one on the line (refused above, because neither reaches the page).

**Decided by:** the maintainer, who ruled for the last commit of 22 December as the state that release describes.
Which commit that is, the clause and its wording are assistant work under that instruction; the hash differs from
the one first proposed for it, on the evidence of the two builds above.

### D427 — v0.1.0's source count corrected from 1,922 to 1,921 (2026-12-25)

**Decision:** the two places in v0.1.0 that said the site cited 1,922 sources now say 1,921. The maintainer chose
to correct the figure rather than annotate it.

**Why correct rather than annotate:** the changelog exists so that a reader can check a release against what
shipped. A figure that a build of the commit the release names contradicts defeats that, and an annotation would
leave the wrong number standing in the sentence a reader quotes.

**Method:** `8a9cc5a`, the commit v0.1.0 names under D411, was exported and built. Its References page reads
"Every source the site cites (1921 references)". The other three figures in the same sentence were checked
against the same build and are right: 69 static pages, 21 status categories, 321 rows.

**Both places were corrected, not only the Summary.** The figure appears once in v0.1.0's Summary and once in the
References bullet below it. Leaving one would have put two counts of the same thing in one release, which is the
drift this project keeps finding in other forms.

**The discrepancy was found only because the release gained a commit to build.** Nothing in the data or the suite
compares a figure a release published with the tree that produced it, and no check would have caught this. That
is D408 paying for itself on the day it landed.

**Alternatives considered:** leaving the figure and noting the difference in the entry (refused above); and
looking for a definition of "sources" under which 1,922 would be right (none: no count in the data at that commit
gives it, and the page's own word is references).

**Decided by:** the maintainer, who chose correction over annotation and gave the reason above. The method, the
check of the other three figures and the correction of the second place are assistant work under that
instruction.

### D433 — v0.4.0 is dated the day its work was done, not the day it was written up (2026-12-27)

**Decision:** the thirty-four entries that sat under `## Unreleased` became `## [v0.4.0] - 2026-12-25`. The release is dated 25 December, the day its work was built and published, and not 27 December, the day its heading was written. `## Unreleased` stays in the file as a bare heading, which the page drops while it is empty.

**Why 25 December:** it is the day the state this release describes was published, and the day its named commit, `0f985cc`, was authored. The heading itself was written on 27 December, after the work had shipped.

**The commit line carries the clause of [D411](#d411--v010-names-the-last-commit-of-22-december-and-its-line-says-that-is-a-state-and-not-a-cut-2026-12-25).** It reads `Commit: 0f985cc`, then says that this is the last commit of the work the release records rather than a commit that cut it. The commit that introduces the heading is not `0f985cc`, so a heading search does not find the hash the line names, which is v0.1.0's situation exactly; without the clause, the line would claim a cut that never happened ([D408](#d408--each-release-names-the-commit-it-shipped-at-2026-12-25)).

**So the clause is now a form, not a one-off.** The file's preamble said v0.1.0 carried the only such clause. It now says v0.1.0 and v0.4.0 both carry one, and gives each its reason. The clause is worded close to v0.1.0's, so a reader meets the same shape twice.

**The line otherwise follows the existing rules unchanged:** the short hash as plain text ([D410](#d410--the-commit-is-the-short-hash-as-plain-text-and-not-a-link-2026-12-25)), and no commit under `## Unreleased` ([D409](#d409--the-unreleased-section-carries-no-commit-2026-12-25)).

Correction (2026-12-27): the branch was re-signed on 27 December, which gave the named commit a new hash. It was `ad8d4ce` and is now `0f985cc`, with the same content and the same author date, 25 December; the changelog line and this entry name the new hash.

**The test that checked the commit line was widened, not re-pointed.** It checked only the newest release, against the full line, so a clause would have failed it. It now checks every numbered release, matching up to the end of the hash, so a clause neither breaks it nor lets a release slip past; keying it on v0.3.0 was refused, because it would go stale at the next release and drop the newest one from coverage.

**Alternatives considered:** dating the release 27 December, the day of the cut, put to the maintainer and refused.

**Decided by:** the date is the maintainer's ruling, asked with 25 December recommended and 27 December as the alternative. The clause is an assistant application of D411 to a second case, which the maintainer has not been asked about. The test widening is an assistant default under the orchestrator's instruction.

### D445 — v0.5.0 is cut on 27 December 2026, and the next release is v0.6.0 (2026-12-27)

**Decision:** the entries under `## Unreleased` become `## [v0.5.0] - 2026-12-27`, and a bare `## Unreleased` stays above it, as in [D433](#d433--v040-is-dated-the-day-its-work-was-done-not-the-day-it-was-written-up-2026-12-27). The next release is v0.6.0, by the maintainer's instruction of 27 December 2026: "close v0.5.0; the next update will go on v0.6.0".

**What it holds:** 33 entries.

- 9 Added, 10 Changed, 9 Fixed, 1 Security, 2 Build and 2 Documentation.
- Before the cut, Unreleased held entries only for the passkey category, [D442](#d442--passkey-authenticators-get-a-category-of-their-own-under-wallets-rating-the-authenticator-alone-2026-12-27), and for the design, recorded in [D443](#d443--an-upgrade-path-can-say-who-ordered-its-steps-where-no-single-body-published-them-2026-12-27) and the entries it lists. The cut adds the entries the file's own rule gives the work of D435 to D438, D440 and D441, and the v0.4.0 hash fix.
- The largest single change is Ethereum's Accounts cell, moved from `planned` to `testing` on a devnet ([D441](#d441--ethereums-accounts-cell-moves-to-testing-devnet-on-hegota-devnet-0-2026-12-27)).

**Left out, under "What earns an entry":**

- D434: the YubiHSM 2 row gains sources, and no level moves.
- D435's Aptos item: the same claim, now made on Aptos's own channel.
- D437: a source added.
- D444: a link dropped, and the dates sentence reworded with the same claim.
- The Bitcoin Accounts cell rewritten as a summary, because every clause is kept in the details.
- Two Cloudflare cells that showed a standard marker literally. The claim was the same, only its rendering was broken.

**Why MINOR:** the release adds a category, Passkey authenticators, and a row, X Layer. The Versioning rules call something added MINOR. Under 0.x, 0.4.0 therefore becomes 0.5.0.

**SHRINCS's 4,615 bytes is filed under Changed, not Fixed.** The entry carried 4,619 under its read date of 11 December, which is what the draft said until it changed on 15 December. That is the treatment v0.2.1 gave Ethereum's revised leanSPHINCS figures.

**The commit line names the last commit before the cut, with a clause.** The cut commit cannot name its own hash, and the branch is re-signed after a release is cut. Re-signing gives every unsigned commit a new hash, the cut included.

- The line reads `Commit: df4569f`, then a clause saying that this is the last commit before the cut and that the line names the cut commit once the branch is re-signed.
- After the re-sign, a follow-up names the cut commit's new hash and drops the clause, as the v0.4.0 hash fix did.
- `df4569f` is unsigned too, so the hash in the clause is not final either. The clause says what the line will name, not that this hash stays.
- The file's preamble now says v0.5.0 carries such a clause, and why.

**Status (2026-12-28):** the branch was re-signed and pushed. v0.5.0's line now names its cut commit, `c334508`, with no clause, and the preamble states the clause form as the rule for any release cut before a re-sign.

**Why a line, and not none until the re-sign:** the changelog tests require a commit on every numbered release ([D408](#d408--each-release-names-the-commit-it-shipped-at-2026-12-25)). A release with no line would need an exemption in two tests, which weakens that check. The clause form of [D411](#d411--v010-names-the-last-commit-of-22-december-and-its-line-says-that-is-a-state-and-not-a-cut-2026-12-25) keeps every check and every line honest.

**Alternatives considered:**

- no commit line until the re-sign, refused because it needs a weaker test;
- dating the release 28 December, the day the cut commit was made, not chosen because the maintainer's instruction and the work it closes are of 27 December, which is D433's rule for the date.

**Decided by:** the maintainer, for the cut and for v0.6.0 as the next release. The entries, their change types, the commit-line form and this wording are assistant defaults, accepted by the orchestrator.

### D465 — v0.6.0 is cut on 29 December 2026 (2026-12-29)

**Decision:** the entries under `## Unreleased` become `## [v0.6.0] - 2026-12-29`, and a bare `## Unreleased` stays above it, as in [D445](#d445--v050-is-cut-on-27-december-2026-and-the-next-release-is-v060-2026-12-27). The number is the one D445 set for the next release.

**What it holds:** 27 entries.

- 7 Added, 13 Changed, 2 Fixed, 3 Build and 2 Documentation.
- The plan #79 work is the Added entries, the three Build entries and the two Documentation entries. The Changed and Fixed entries also hold the re-checks made since v0.5.0, among them Kaspa, Robinhood Chain, BitGo, Upbit and the Internet Computer.
- Left out, under "What earns an entry": the phone level fold and the shorter filter hint (layout only, D463), and the as_of dates of re-checked rows whose answer did not change.

**Why MINOR:** the release adds things a reader can use: the "Usable today" line, the `via` tag, the Checked line and Sort by, the downloads with their Data page, the feed, the correction form, and the eleventh Old keys label. The Versioning rules call something added MINOR, so 0.5.0 becomes 0.6.0.

**The commit line names the last commit before the cut, with a clause,** for the reason D445 gives: the cut cannot name its own hash, and the branch is re-signed after a release is cut. After the re-sign, a follow-up names the cut commit's new hash and drops the clause.

**Status (2026-12-29):** the branch was re-signed and pushed. v0.6.0's line now names its cut commit, `0b072f2`, with no clause.

**Decided by:** the maintainer set the number in D445; the cut is the release step of plan #79, which the maintainer approved.

### D424 — A figure's drawing and its description must state the same magnitudes (2026-12-25)

**Decision:** `build.py --check` now fails when a number drawn inside a diagram's SVG appears nowhere in that diagram's own caption or description. It is an error, not a warning, and there is no per-diagram allowlist.

**Why:** a figure states every fact twice, once in the drawing and once in the text description beside it, and until now nothing compared the two. The drawing is an image, so `--check` read the data and not the picture, and a search of `data/` for a wrong figure found nothing because the number was rendered into the SVG. The wrong byte count of [D417](#d417--the-registration-figure-said-72-bytes-where-eip-8483-says-80-and-one-claim-in-it-is-older-still-2026-12-25) was served for thirteen days under a description that gave the right one.

**Which numbers must match: a magnitude, and the number only.** A drawn number is in scope when it stands as its own word and its value is at least 13. The standalone-word test excludes every number welded into an identifier by construction, with no list to maintain: `ML-DSA-44`, `secp256k1`, `0x02`, `v0.11.11`, `P-256`, `3-of-5`, `SHA2-256`, `X25519` and `NU6.3` all have a letter, a dot or a hyphen against the digits.

**A unit is never normalised, and that is what makes the rule safe.** A rule that maps "B" to "bytes" is the same rule that can map bytes to bits, and so can normalise two different facts into agreement. Comparing the bare number needs no unit table, so that failure has no way in. The only normalisations are stripping a thousands separator and resolving a `[[std:…]]` marker to the document's own name, and neither can change a fact.

**So the check verifies how many, and never of what.** A drawing reading "80 bits" against a description reading "80 bytes" passes it. This is deliberate: the unit is what a reader can check at a glance and the digit is what they cannot. It is written down here, and pinned by a test, so that nobody later believes the check covers more than it does.

**Two asymmetries, both deliberate.** The drawing is read strictly and the prose permissively: a number inside a hyphenated adjective counts, so a description saying "a 40-byte public key" satisfies a drawing saying "40 B". The cost is that an identifier in a description could supply its digits to the drawing, which the floor of 13 keeps narrow.

**The number-word mapping was considered and rejected.** Letting "four validators" in prose satisfy a drawn "4" pins five numbers across the corpus and two of those five are coincidence: "one layer up" in the SLH-DSA description pins the "1" of "Layers 1 to d−2", which it has nothing to do with. Small cardinals appear in every paragraph of English, so pinning them is nearly free and therefore nearly meaningless. It is recorded because the next person will propose it again.

**The check reads portrait variants too**, since a portrait variant is a third place the same fact is written. It also fails when a number is split across two adjacent `<text>` nodes, which would leave it reading fragments and silently seeing nothing. PlantUML emits one `<text>` per line of a label and has never split one here, so that guard exists to make the check fail loudly rather than quietly stop working.

**Cost:** 30 ms and 267 KB read for the whole corpus, measured over five runs, against a diagram suite of 1.3 s and a full suite of six minutes.

**Alternatives considered:** a warning rather than an error, refused because a warning in a 199-warning baseline is invisible; an allowlist for the figures that fired, refused because an allowlist is a place for the next wrong number to hide; and checking the figure against the row it illustrates, refused on evidence in [D425](#d425--a-figure-is-checked-against-its-own-description-not-against-the-row-it-illustrates-2026-12-25).

**Decided by:** the maintainer, who chose the error over the warning variant and took the reason above for refusing an allowlist. The rule, its scope and the measurements are assistant work under that instruction.

### D425 — A figure is checked against its own description, not against the row it illustrates (2026-12-25)

**Decision:** the number check of [D424](#d424--a-figures-drawing-and-its-description-must-state-the-same-magnitudes-2026-12-25) compares a drawing with its own caption and description. It does not compare a drawing with the category row it illustrates.

**Why: the stronger-sounding check is vacuous, and the evidence says so.** Comparing each chain figure against its row leaves 1 of 41 drawn magnitudes unmatched — and the one that fires is the *correct* `80` of the Ethereum registration figure, which the row never states. It fires on the broken figure too, so a maintainer reading its output cannot tell the fix happened.

**The reason the other forty pass is the real finding.** A row serialised to JSON is a grab-bag of dates, gas figures, block heights and URL fragments, so almost any number lands somewhere in it by chance. A check that passes for that reason is worse than no check, because it reports agreement it never established.

**There is also no link to follow.** A `data/diagrams.json` entry carries a title, a caption, a description, a size and its placements, and no row id; the chain is inferable only from a placement slot, and a diagram that illustrates no row has none at all.

**What this check cannot do, and what covers it instead.** Where a drawing and the row disagree and the description agrees with the drawing, no comparison inside the repository helps: both statements are wrong together. Only re-reading the source catches that, which is the discipline already recorded for pinned citations in `CLAUDE.md`.

**Decided by:** an assistant proposal the maintainer accepted, on the measurements above.

### D426 — Three figure descriptions amended so the number check runs with no allowlist (2026-12-25)

**Decision:** three descriptions in `data/diagrams.json` now state a figure their drawing already stated, so the corpus passes [D424](#d424--a-figures-drawing-and-its-description-must-state-the-same-magnitudes-2026-12-25) with no suppressions.

- `stateful-hash-based-xmss-lms` cites `[[std:rfc-8391]]` and `[[std:rfc-8554]]`, which its drawing names and its description did not.
- `hybrid-key-exchange-x25519-mlkem768` gives the two totals its drawing computes, 1,216 bytes and 1,120 bytes.
- `abelian-spend-authorisation` gives the date its drawing carries, November 2023.

**Why amend rather than suppress:** each of the five was the drawing saying something its description did not, which is the thing the check is for. None was a factual error, and all five closed with a sentence or a citation, so there was nothing to put on an allowlist.

**The RFC citations were a source-policy call, not a tidying edit.** The figure named two documents the description never cited, and adding a citation to a published description is a decision about what the page claims to rest on. The maintainer's answer covered them.

**Each amendment is a fact already published in the drawing, verified before being written into prose.** The two totals are sums of components the description already gave (1,184 + 32 and 1,088 + 32). The Abelian date is `[[CH-0294]]`, the PQRingCTX library's first commit of 17 November 2023, which the chain's own row already states.

**Decided by:** the maintainer, who directed that the descriptions be fixed so the check needs no allowlist, and whose answer covered the two RFC citations. Which sentences change is assistant work under that instruction.

### D456 — CI runs the data check, a full build and the suite on every push and pull request, with made-up rank and price fixtures (2026-12-28)

- **Decision:** `.github/workflows/check.yml` runs on push and pull request with `permissions: contents: read`. It runs `build.py --check`, a full build into a temporary folder, and the unittest suite, on Python 3.12. Every action is pinned by its full commit hash, with the release in a comment.
- **Fixtures:** CI has no real rank or price file, so it passes `tests/fixtures/market-rank-72.json` (made-up ranks keyed by CoinMarketCap id) and `tests/fixtures/bitcoin-price-made-up.json` (a made-up price). No real market data is committed.
- **The switch:** with `PQ_FIXTURE_RANKS=1`, the suites that build the real site (`tests/test_data.py`, `tests/test_checks.py`, `tests/test_checks_v2.py` and every suite built on it, `tests/test_layout.py`) read the fixtures, through `tests/ci_fixtures.py`. Without it a local run is unchanged and as strict as before, and a local `--check` without the real rank file still fails. `tests/test_channels.py` already skips its account-graph check, with its reason, when the graph is absent.
- **Decided by:** the maintainer, approving plan pq-improvement-report (D8, D28); Python 3.12 and the hash pinning were assistant defaults, accepted (D34, and the maintainer's answer to keep hash pinning). Playwright and the accessibility checks stay local. GitHub's workflow lockfile is noted in the README as a later option.
- **Why:** a push that breaks the data check, the build or the suite should fail visibly before GitHub Pages serves it. Playwright stays local because it needs Docker and takes about ten minutes. (The maintainer, 2026-12-29, in interview.)
- **Alternatives considered:** also running Playwright in CI, or no workflow; a `--ci` flag on `build.py` (chosen first, then replaced by the synthetic fixtures); running the data check outside CI.

### D458 — `build.py --stale` lists what has not been checked for 14 days, by hand only (2026-12-28)

- **Decision:** `python3 -I build.py --stale [--days 14] [--today YYYY-MM-DD]` covers all 22 categories. It prints each row whose `as_of` is more than the threshold before today, and each None cell whose "(searched YYYY-MM-DD)" date is. It writes nothing and exits 0.
- **Decided by:** the maintainer, approving plan pq-improvement-report (D11); the flags and the 14-day default were an assistant default, accepted (D38).
- **Why:** re-checking a row is research done by hand, so a scheduled job would only produce a list nobody acts on at that moment; running the report before a re-search round is enough. The maintainer chose "Local only" over the recommended scheduled workflow, and gave this reason on 2026-12-29 in interview.
- **Alternatives considered:** a scheduled workflow that only reports (recommended), or one that opens an issue.

### D459 — The data is downloadable as JSON and CSV, with a Data page, and the changelog has an Atom feed (2026-12-28)

- **Decision:** every build writes `docs/data/<category>.json` and `docs/data/<category>.csv` for the 22 categories, and `docs/data/references.json`. A Data page (`data.html`, in the About menu after Changelog) gives the licence, the files, what each field means and how the markers read. The build also writes `docs/changelog.atom`.
- **The JSON** is the category as the site loads it, with the `[[ref]]`, `[[std:…]]` and `{{term|label}}` markers kept as stored. Each Blockchains row with an Accounts cell gains `usable_today`, computed by the same function as the page's line, never stored in the data.
- **The CSV** has one line per row: `id`, `name`, `as_of`, then for each layer of the category `<layer>_level`, `_where`, `_via`, `_short` and `_refs` (ids separated by spaces). An absent layer leaves its cells empty; the full texts are in the JSON only.
- **`references.json`** is one object keyed by reference id. Each reference is given as stored, plus `category`: the category whose file holds it (`permissioned` and `privacy` map to `permissioned-ledgers` and `privacy-protocols`), or the file's name for another page's references.
- **The feed** has one entry per numbered release; the unreleased section is left out, because it has no date and changes with every landing. An entry's `id` is `tag:rya-sge.github.io,2026:post-quantum-migration/changelog/<version>`, its `updated` the release date at midnight UTC, and its content the page's own HTML for that release. It is parsed by the page's own reader, so the two cannot disagree.
- **The feed id is written as a constant**, not derived from the site's address, so a move of the site does not make a reader's feed show every release again as new.
- **Where it is announced:** a `<link rel="alternate" type="application/atom+xml">` in the changelog page's head, and visible links on the changelog and Data pages. The link loads nothing, so the Content Security Policy is unchanged.
- **The sitemap lists the Data page only.** The data files and the feed are downloads, not pages.
- **The Data page quotes markers with character references for the brackets and braces**, so the output check and the test that refuse a page carrying an unresolved marker (D237) still hold for every page; the reader sees the same characters.
- **A file is a copy, not a source.** The Data page says so, and asks a reuser to cite the row's own sources; the data and text stay under CC BY 4.0, as the Terms of use say.
- **Why:** plan pq-improvement-report (its D9, D15, D32, D33 and D41), approved by the maintainer on 28 December 2026; the formats are assistant defaults the maintainer confirmed in that approval.
- **Alternatives considered:** a feed of row updates instead of releases, and no feed, both declined in that plan; the CSV carrying the full texts, left out because one cell's text with its markers makes the file unreadable in a spreadsheet, and the JSON already has them.
- **Decided by:** the maintainer, through the plan's approval. The field layout of the CSV and the `category` mapping of `references.json` are assistant work within it.

## Workflow and commits

### D105 — Plan first, stop at each phase (2026-12-09)

- **Decision:** each version starts from a written plan that the maintainer approves; the build starts only on the maintainer's explicit go. Work runs in phases with several builders in parallel, stops after each phase for the maintainer, and ends with a validator (up to three fix rounds), a browser walk and the maintainer's own check before any push.
- **Decided by:** the maintainer, choosing the recommended options at each plan interview (first plan and plan v2).
- **Why:** not recorded beyond the choice of options.
- **Alternatives considered:** running through without stops; a validator after each phase.

### D106 — A cryptography review before the tests (2026-12-10)

- **Decision:** a cryptography review reads the site's crypto facts after each build phase. Wrong or misleading findings are fixed before the tests, in a short fix phase when they are more than a small fix.
- **Decided by:** assistant default, accepted. First plan, D5 and D24; plan D22.
- **Why:** the first review found 2 wrong and 5 misleading statements.

### D18 — Commits: unsigned by the assistant, signed by the maintainer (2026-12-10)

- **Decision:** the assistant makes small fixes directly and commits them unsigned, with no AI attribution line. The maintainer re-signs every commit and pushes. No push, merge to `main` or deploy without the maintainer's yes for that action.
- **Decided by:** the maintainer ("you can commit yourself but at the end I will sign all commit myself"; "no claude" attribution). Plan D18; first plan, D28.
- **Why:** dispatching each small fix to a builder cost more than the fix; the maintainer keeps control of what is published and signed.

### D25 — Commit signing off for the whole repository (2026-12-11)

- **Decision:** during a build run, unsigned commits are allowed in the whole repository, not only in the builders' own copies; the maintainer re-signs the branch at the close.
- **Decided by:** the maintainer ("Whole repository"). Plan D25.
- **Why:** the builders cannot sign commits.
- **Alternatives considered:** unsigned commits only in the builders' own copies.

### D26 — Test edits: counts and fixtures need no question (2026-12-11)

- **Decision:** a test edit that only updates expected counts or fixtures to match the data or an approved decision needs no question. An edit that removes, skips or weakens an assertion goes to the maintainer with its diff and its reason.
- **Decided by:** the maintainer ("Approve + standing rule"). Plan D26.
- **Why:** five mechanical test edits in a row had each waited hours for an answer.

### D107 — Ship version 2 before version 3 (2026-12-11)

- **Decision:** version 2 was pushed first; version 3 started from the pushed branch, with its own plan, approval and checks.
- **Decided by:** the maintainer ("Push v2 first, then v3").
- **Why:** not recorded.
- **Alternatives considered:** folding the new content into the version 2 run.

### D142 — Triage before building, two expert reviews after (2026-12-14)

- **Decision:** each review was triaged claim by claim against primary sources before any row was built, with a cryptography review and a smart-contract review of the bridge claims. After the build, both experts reviewed the merged text and the maintainer picked which findings to apply.
- The maintainer chose to apply all of them. Three were applied only in part:
  - THORChain: the expert's wording on the XMR vault's signatures has no source on the site, so the row says its XMR signing code was not read.
  - Linea: "the former Consensys/linea-monorepo" became "GitHub redirects Consensys/linea-monorepo there", since the cited README lines do not name the rename.
  - `ecdsa-p384`: the quantum figures now read as an estimate, the expert's minimal variant, without its sentence on later, lower estimates.
- The reviews themselves are never cited (D27).
- **Decided by:** the maintainer ("Triage first", and "All of them"; plan D16, D17, D54); the three partial applications by the assistant, under delegated authority.
- **Why:** as in the coverage run (D106), a cryptography review comes before the tests.

### D143 — Commits and test edits in this run (2026-12-14)

- **Decision:** every run commit is unsigned with no attribution line; the maintainer re-signs the branch, then merges and pushes.
- Seats change tests only for counts and fixtures before the test phase. The assistant writes the decision log and rebuilds `docs/` at the end, in its own commit.
- **Decided by:** the maintainer ("Same as last run", plan D20); the rest are assistant defaults the maintainer accepted (plan D21–D23).
- **Why:** the maintainer re-signs everything at once.

### D161 — Later phases run on fresh seats (2026-12-14)
- **Decision:** a phase that builds on merged work runs on new seats whose worktrees are cut after those merges, rather than on the earlier seats' worktrees.
- **Decided by:** assistant default accepted by the maintainer ("Yes start P2").
- **Why:** a seat's worktree is cut at its join, and rebasing it is not part of the allowed workflow.

### D169 — Plan #71 run: ownership, small fixes and test phase (2026-12-15)

- **Decision:** both Fireblocks rows were built by one seat, so the test that links them stays green at each merge. The assistant made the small fixes itself, among them EJBCA's transport cell, found by a test in the test phase.
- Seats changed tests only for counts and fixtures before the test phase. One test edit followed the maintainer's level pick and kept its strength (Google Confidential Space).
- **Decided by:** assistant defaults the maintainer accepted (plan #71 D19, D23).
- **Why:** not recorded.

### D182 — Plan #72 run: phases, fresh seats and one rebuild (2026-12-15)

- **Decision:** plan #72 ran as four phases of four seats each: groundwork, features, tests, then a validator alone.
  - Each phase joined fresh seats from the branch's tip.
  - Tests were written in their own phase, after the features.
  - The orchestrator made small fixes itself.
  - The run branch has no merge commit, and `docs/` is rebuilt once, as the last commit before the validator, so the maintainer's re-sign keeps it.
- **Why:** the 2026-12-15 re-sign of plan #71 dropped a merge's rebuild.
- **Decided by:** assistant default, accepted by the maintainer (plan #72 D24); the maintainer let the run go from the tests to the validator without a stop.

### D183 — Validator findings for plan #72, partly applied (2026-12-15)

- **Decision:** the validator judged the run ready, with four nits.
  - Applied: a tooling detail in Bittensor's explorer cell became "the page could not be read".
  - Kept: two stablecoin references (ST-0010, ST-0011) share a URL with a chain reference, so each category's reference list cites its own copy; the build warns and does not fail.
  - Kept: the Taurus level change ships with this plan, although the plan changes no level itself; the maintainer decided it (D170).
  - Kept: Abelian's exchange cell stays "not found", although it cites MEXC's closed deposits; the maintainer chose "not found" with a mention of MEXC (D175).
- **Why:** the Taurus and Abelian findings follow the maintainer's own rulings of the same day. For the shared URLs, each page keeps its own reference list, so a source cited on two pages gets an entry in each, and the warning is accepted (the maintainer, 2026-12-15).
- **Decided by:** assistant, under delegated authority, following the maintainer's rulings.

### D184 — The decision log's contents list is regenerated after each entry (2026-12-15)

- **Decision:** after adding a decision, the contents list between the `<!-- toc -->` markers is regenerated with a script, never edited by hand; the repository's CLAUDE.md says so.
- **Why:** the hand-kept list had drifted: 24 entries, D146 to D169, had no line.
- **Alternatives considered:** a repository test that fails when a heading has no line; no change.
- **Decided by:** the maintainer, from an assistant proposal.

### D213 — The AI-language check over the published prose, partly applied (2026-12-17)

- **Decision:** the site's published prose was read by the AI-language check and three sentences were rewritten; the remaining 61 candidates are kept, with the reasons below.
  - Rewritten on the About page: "a cell short enough to read at a glance" became "a cell that is already short". The condition the sentence states is shortness either way.
  - Rewritten in the Learn lesson on hybrids and agility: "whether a hybrid really mixes different assumptions" lost *really*. Deleting the word costs the sentence no fact.
  - Rewritten in the Node upgrades intro: "a chain sits where its own newest entry puts it" became "chains are ordered by their own newest entry". The ordering rule is now named instead of implied, and the consequence the sentence already gave is unchanged.
  - Rewritten in the Learn lesson on separate dependencies: "The same applies to issuers that move their own tokens across chains" now names what applies, the dependence on a classical committee, instead of pointing back at the previous paragraph.
  - Rewritten where a parenthesis carried a whole clause rather than a gloss: three in the Mosca inequality entry, two criteria in the About page's level list, the provider-page list, the P-384 and P-521 entry's qubit estimate, the commercial-cryptography candidate counts, and the physical-model list in the Quantum computers page. Each became a sentence or a colon, and the facts are unchanged.
  - Kept: the dash in the Privacy protocols intro, because it is inside a quotation from Ethereum Research. Quoted text is not rewritten, and the next run will flag it again.
  - Kept: acronym glosses, code-shaped brackets such as `isValidSignature(hash, signature)` and `(0x1626ba7e)`, and the CMVP certificate numbers. These read as the check's false positives: the bracket is the notation, not padding.
- **Why:** the rewrite must not add or weaken a claim, so a candidate is fixed only when the wording, and not the fact, is what the check is objecting to. The prose covered was the seven Learn lessons, the Quantum computers page, About, Gaps, Guidance, Privacy, Terms of use, the Node upgrades intro, the glossary and all twenty category intros.
- **Alternatives considered:** keeping every parenthesis on the ground that this site's register is enumerative, which left clauses hidden in brackets that a sentence carries better; recording each kept candidate in the checking tool's own ledger, which is keyed to temporary file names and would not have survived the run.
- **Status:** two gaps in the check itself are recorded as follow-ups, not closed here: the density script skips lines that begin with a dash, so the three-sentence rule never reached the cross-category gaps, the guidance rows or the bulleted glossary blocks; and the per-category gap texts were never extracted at all.
- **Decided by:** the maintainer asked for the pass at the end of plan #73; which candidates to fix and which to keep is an assistant judgement under that request.

### D214 — Crossmint's Stellar signers are Live, and three smart-wallet rows name their scheme (2026-12-17)

- **Decision:** the smart-wallet news refresh of 17 December 2026 changed one level and three claims.
  - **Crossmint Wallets: None of the "planned" wording survives — the row moves to Live (announced).** Crossmint states post-quantum signers "are available today" on Stellar, and the one mainnet transaction it cites was read back from Stellar's public-network Horizon as successful, at ledger 66014594 on 15 December 2026.
  - **Not In production, and not Partly live.** D62 asks for proof of use beyond the provider's own announcement, and a single cited transaction with no volume claim does not show use; Crossmint's own announcement calls the client's work a test of "post-quantum ready technology". D80 asks for real use, which the same reasoning rules out.
  - **Safe keeps Planned, but no longer "no scheme is named".** A leanSPHINCS verifier, an ERC-1271 signer and a signer factory are merged into Safe's own contracts repository, and the version is bumped to 1.6.0; the latest tag and release are still v1.5.0 of 3 July 2025, so nothing has shipped.
  - **Ambire keeps Planned, and names leanSPHINCS** in its own post of 14 December 2026. Its "early 2027" date is for the first batch of the Ice device, so it stays in the row text and is not a milestone, under D70.
  - **Kohaku, the OpenZeppelin Starknet verifiers and Coinbase Smart Wallet do not move.** Everything published after their dates is third-party, with no reply from the maintainers.
  - **The category's gas sentence was wrong as written.** It gave 1.7M to 8.4M gas as the cost of verifying "one post-quantum signature"; that range is the Kohaku account's measurement of lattice schemes. The sentence now says lattice, and Safe's own measurement of about 250k gas for a leanSPHINCS verification is given beside it.
- **Why:** each change is taken from the project's own repository, documentation, blog or forum, and the one level change is the only claim an independent read could confirm. The gas correction follows from comparing the two projects' own numbers: the old sentence was true of what Kohaku measured and false as the general claim it appeared to make.
- **Alternatives considered:** In production for Crossmint, rejected for want of cited use; a dates-to-watch entry for Ambire's "early 2027", rejected because a company target for a device is not a post-quantum commitment.
- **Decided by:** the maintainer asked for the refresh at the end of plan #73; the levels follow the published ladder, and the Crossmint call was reviewed in the run before it was applied.

### D215 — The wallet news refresh of 17 December 2026, and what a "nothing found" sentence must say (2026-12-17)

- **Decision:** the refresh asked for at the end of plan #73 ran over Software wallets, Hardware wallets and Smart wallets. Six levels changed, all from the projects' own sources.
  - **Coldcard, coin keys: None to Research.** Coinkite published signing benchmarks on 8 December 2026 and bounded them itself: "experimental work, not released COLDCARD firmware", and "normal release firmware excludes it completely".
  - **Tangem, coin keys: None to Planned.** A leanSPHINCS co-signature was demonstrated on Ethereum mainnet on 10 December 2026, and Tangem wrote six days later that "post-quantum signing is not yet live for users", with no release date. One demonstration is not real use, so Partly live was refused.
  - **ELLIPAL, coin keys: None to Planned.** A dated roadmap on its own blog, first wave January 2027. No algorithm is named anywhere on the page, and the row says so.
  - **Passport, coin keys: None to Research**, and the QuantumLink algorithms are now named as ML-KEM-512 and ML-DSA-44 instead of the pre-standard name the documentation uses. Foundation's own bound: the demo apps "are not for holding bitcoin".
  - **Phantom: None to Planned**, and **Rabby: None to Research.**
  - **Crossmint: Planned to Live**, recorded separately in [D214](#d214--crossmints-stellar-signers-are-live-and-three-smart-wallet-rows-name-their-scheme-2026-12-17).
- **Decision, on absence claims:** a cell or milestone that reports finding nothing now names the channels that were read, because a dated "nothing found" is a claim like any other. Where a channel could not be read, the row says so rather than leaving the reader to assume it was covered.
- **Why:** two absence claims in this data were false when written. Coldcard's row said "nothing published (searched 2026-12-09)" while Coinkite's benchmark post was dated 8 December, and Phantom's row recorded a search on 9 December, the day Phantom published its plan. The bare form hides which channels a search covered, so it cannot be checked, and a reader cannot tell a thorough search from a shallow one.
- **Status:** only the rows whose channel coverage a scan actually recorded were reworded. Of 45 absence claims across the three categories, none named a channel before this change; the remainder are a recorded follow-up, because writing a channel list for a search nobody can produce would assert coverage that does not exist.
- **Alternatives considered:** rewording all 45 at once, refused for the reason above; leaving the two false claims and treating the whole set as a later job, refused because they are known to be wrong today.
- **Decided by:** the maintainer asked for the refresh and for the channel rule; which rows the rule could honestly reach is an assistant judgement, reviewed in the run.

### D216 — Claims left out of the wallet rows, and why (2026-12-17)

- **Decision:** several findings from the refresh were deliberately not recorded.
  - **Unverified wording from X stays out.** Only posts read back through the official oEmbed endpoint are quoted. That keeps out a claim that a device is "the only post-quantum hardware wallet available today", which also contradicts that project's own site, and the launch posts of Q-Proof, whose account could not be confirmed from a page its author controls.
  - **Third-party claims about a project stay out**, however plausible: a wallet named in another vendor's launch post, a hardware wallet named in an unrelated project's test, reported remarks from an interview published by a third party, and an unreviewed article page.
  - **Two Blockstream Research items are named in the Jade row but recorded as not applying to it**, because neither the hash-based library nor the Liquid confidential-assets design mentions Jade or any device.
  - **BitBox stays at None**, although it published a statement of intent, because it names no scheme, no date and no component; the published scale puts a statement of intent with none of those at None.
- **Why:** the site's own source rule is that a project's status comes from the project, and the published scale decides the level. Each of these would have raised a row on evidence the row's own subject never gave.
- **Status:** three reference dates could not be settled and are a follow-up, not a guess: a Blockstream quarterly update cited with a year only, and two release pages that show day and month without a year.
- **Decided by:** assistant, under the project's source policy, reviewed in the run.

### D219 — The channel layer turns on whether a key exchange exists, not on whether the device is air-gapped (2026-12-17)

- **Decision:** a hardware wallet's channel cell is set by one question: does a key exchange exist on this device?
  - **It exists, it is classical, and nothing is published about replacing it: None.** There is a real thing to plan, and no plan was found.
  - **It does not exist at all: n/a.** Nothing is there for a post-quantum algorithm to replace.
  - **SeedSigner moves from None to n/a.** Its own cell already said "QR codes only (air-gapped), no key exchange", which contradicted a level meaning "no published plan found". Transactions pass as PSBTs through the camera and the screen, so there is no channel to migrate.
- **Why, and the counterexample that decides it:** "air-gapped" does not settle the channel layer, because **Passport is air-gapped and its channel is Live** — Passport Prime's QuantumLink is a Bluetooth link to its companion app, using ML-KEM-512 and ML-DSA-44. A rule keyed on the device's category would have moved the strongest post-quantum result in the table. The device's marketing description is not evidence about its data channels.
- **Alternatives considered:** moving every air-gapped device to n/a as a class, refused for the reason above. Coldcard, Keystone and PQ1 were each checked instead of moved: Coldcard has USB and the Q has NFC, Keystone has USB and microSD, and PQ1 has not shipped, so its channel is not established either way. All three stay as they are.
- **Status:** a follow-up is recorded, not applied here. None now carries two different statements in this column: "nothing published", and "a classical channel exists and is described, with no post-quantum plan". Both are no plan under the legend, so neither is wrong, but the second is better evidenced and a reader cannot tell them apart from the level alone.
- **Decided by:** the maintainer's reviewer, on the evidence of the sixteen rows; an earlier blanket change to one row was proposed by an assistant and withdrawn before it shipped, for the same reason this entry records.
