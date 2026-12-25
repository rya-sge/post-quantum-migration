# Changelog

What changed on the Post-quantum migration tracker: what the site now claims that it did not claim before, the pages that show it, and the program that builds them.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). The version numbers follow [Semantic Versioning](https://semver.org/spec/v2.0.0/), read as the Versioning section reads it for a site that publishes data rather than software anyone installs.

This is one document for both audiences, and the site's changelog page shows all of it. Each release lists the data first, then the program, the tests and the documentation, so a reader who follows the subject can stop where `Build` begins.

## What earns an entry

The data moves far more often than the program. If every edit became an entry this file would drown, so an entry is earned when the site's **answer** changes, not when the site's **paperwork** changes.

An entry is written when one of these changes:

- a **level** on any layer of any row;
- a **row, category, layer, column, page or lesson** added or removed;
- a **published figure** a reader could quote: a count, an amount, a rank, a deadline;
- a **rule the site states about itself**: what a level requires, what a page counts, which sources count.

No entry is written when only these change:

- the `as_of` or search date of a row whose levels and figures are unchanged, because the row already shows its own date;
- a source added to, or swapped on, a cell whose level and figures stay as they were;
- the wording of a cell that claims the same thing in other words;
- styling, layout, accessibility, tests and refactoring that leave every claim identical.

The one-line test: **would a reader who has already read the page read it differently?** If yes, it earns an entry. If the page says the same thing in other words, or says it as of a newer date, it does not.

A release with many level moves is grouped rather than flattened: one bullet per category, one sub-bullet per row that moved. Sixty one-line changes stay readable that way; sixty top-level bullets do not.

## Versioning

Nobody installs this project. It is a set of JSON data files and a program that renders them into static pages, so what a version can promise is about the pages and the figures on them, not about an API or a storage layout.

- **MAJOR** — a published address stops working, or a level stops meaning what it meant. A page URL retired or renamed, a category folded into another, the site moved to another host, or the nine-level scale redefined. These are the changes that break a reader's bookmark, another site's link, or a quotation somebody published with an access date.
- **MINOR** — the site covers something it did not cover. A page, a category, a row, a layer or a column of a table, a lesson, a glossary term, an algorithm page, or a feature a reader can use, such as the search page or a chart.
- **PATCH** — the site's answer about something it already covers changed. A level moved, a figure was corrected against its source, a rule was restated, or a defect was fixed.

The test to apply, in one line: **does the change add something to count, or change the answer of something already counted?** Something added is MINOR; a changed answer is PATCH.

A level moving from planned to testing is the most interesting thing that happens here, and it is still a PATCH. The version number ranks what a change breaks, not how much a reader cares; the entry itself is what carries the interest.

While the version is `0.x`, the scale and the page set are still settling, so a change the MAJOR rule describes may arrive in a MINOR release. The first `1.0.0` is the promise that it will not.

A version is written with a leading `v` wherever a reader meets it, here and on the changelog page: a release heading is `## [v0.3.0] - 2026-12-24`, and the build refuses one without the `v`. The number inside is the plain semantic version these rules reason about.

## Change types

Each bullet names its subject first, which is the category, the page or the row it is about.

- `Added` — a page, a category, a row, a layer, a lesson, a term, a feature.
- `Changed` — the subject moved. A project published something, and the site now says what the new sources say. What the site said before was right when it was written.
- `Fixed` — the site was wrong. A level, a figure or a statement was not right when it was published, and the entry says what the site said before as well as what it says now.
- `Removed` — a row, a page or a column taken out, with the reason.
- `Security` — the content security policy, browser storage, or anything a page would load from another host.
- `Build` — the program, the tests, the data checks and the publishing workflow, where no page changes.
- `Documentation` — the README, this file, or the decision log.

`Changed` and `Fixed` answer different questions, and a reader needs to be able to tell them apart: one says the world moved, the other says this site was wrong. That is why a `Fixed` entry states the old claim and a `Changed` entry does not.

A level entry names the row, the layer, and the level it left and the level it reached. It carries no source of its own: the row it names is where the sources live, and the entry is written in the same change as the row, so it can never describe a level the row's own sources do not support.

Every release heading carries its date, written `YYYY-MM-DD` as every date in the data is. Dates inside an entry are written in words, because the page shows an entry as prose.

## Unreleased

### Added

- Bitcoin — a page of its own, `chains/bitcoin.html`, the first of nine dedicated chain pages. Everything the site holds about one chain on one page: its graded cells in full, the design in one diagram, the published record, the signature schemes with whether anything has standardised them, the published upgrade path, what becomes of the classical keys, the exposed-keys headline, the documents the row names, and where the chain appears elsewhere on the site. The Blockchains row keeps its summary and its levels and gains one link, the first item of its details.
- Every dedicated chain page states no fact of its own. Its levels, dates, byte sizes, counts and quoted proposals are rendered from the chain's row, from the algorithm entries it names, from the exposed-keys dataset and from the standards file, so a correction to the row corrects the page in the same build. Its own prose carries no reference and no digit: a block that may hold no source cannot carry a claim, and a figure typed into a deep page is the copy that goes stale while nobody re-reads it.
- Ethereum, Algorand, Aptos and Canton Network — a page of its own for each: `chains/ethereum.html`, `chains/algorand.html`, `chains/aptos.html` and `chains/canton.html`, the four migrating chains among the nine. Each one carries its chain's graded cells in full, the published record, the signature schemes with whether anything has standardised them, what becomes of the classical keys, and where the chain appears elsewhere on the site; the published upgrade path on the three rows that hold one, Algorand's "Ready for users" checklist, and the documents the row names where it names any. The Blockchains row of each keeps its summary and its levels and gains one link, the first item of its details.
- The prose of a dedicated chain page says nothing about where the chain stands, only what each section answers and how to read it, so a page cannot fall out of step with its row in words any more than it can in figures.
- Blockchains, Bitcoin — two more proposals in the cryptography-upgrade debate, in one dated detail. Stonehedge, published on 20 December 2026, adds a standalone secp256k1 key type to Waystone with a tripwire that a hidden inner key can override at spend time, so a trigger need not freeze the coins; Freestone, published on 22 December 2026, puts an opt-in tripwire on each leaf of Hashstone instead, so that a trigger disables only the leaves that chose one. Each came from one person outside both groups of authors, and neither has a BIP, a repository or reference code, so the detail quotes each author's own statement of status — "a quick draft of a proposal" and "a rough sketch, not a spec" — and the accounts cell, which carries the two designs' BIP and implementation status, is not touched. The accounts level stays `planned`: a forum draft with no code is further from Bitcoin than the unmerged pull request that already did not move it.
- Blockchains, Bitcoin — the tapscript leaf version 0xc2 is claimed more than once, in one dated detail. Two drafts specify it with different public-key encodings: the Hashstone draft selects the signature scheme by the length of the public key, while CHECKSIGMUX, the source of the flag-byte mechanism Waystone uses, reads a key as a flag byte followed by the key data and defines no flag value for any post-quantum scheme. A third document, libbitcoin's PANIC, did put a flag byte before every key until 23 December 2026, when its author unified it with Hashstone, adopted selection by key length and made it a deployment proposal for BIP-360 and that same 0xc2 draft; the detail dates that change rather than repeat the Hashstone draft's description of it, which was written on 22 December and overtaken the next day. Separately, BIP 441 — "Restoration of disabled script (Tapleaf 0xC2)", a draft numbered and assigned on 25 March 2026 — already uses that tapleaf version for an unrelated proposal restoring disabled script opcodes, which none of the three post-quantum drafts mentions. The consequence a node would face is not stated, because no source states it, and the accounts level stays `planned`.
- Algorithms — a page for "Other lattice-based signatures" (`algorithms/lattice-other.html`), the lattice counterpart of the existing "Other hash-based signatures": the group for a chain's own lattice construction that no standards body has specified. It carries Abelian's PQRingCT and PQRingCTX, with the two signature sizes and the public-key size computed from the library's own serialization functions, the ring degree and modulus the code sets, and the fact that those parameters state no security level and name no paper. A search on 25 December 2026 found no published security result on the scheme, and the page says so where the standardised schemes list their research.
- Abelian, QRL, Zcash and Nervos (CKB) — a page of its own for each: `chains/abelian.html`, `chains/qrl.html`, `chains/zcash.html` and `chains/nervos.html`, the last four of the nine. Each carries its chain's graded cells in full, the published record, the signature schemes with whether anything has standardised them, what becomes of the classical keys, and where the chain appears elsewhere on the site; Abelian's, QRL's and Nervos's also carry the "Ready for users" checklist their rows hold, and Nervos's the one standard its row names. The Blockchains row of each keeps its summary and its levels and gains one link, the first item of its details.
- None of these four pages shows a published upgrade path, because no one of the four rows holds one — the two chains that have signed post-quantum since their genesis and the two that are migrating alike. All four do show what becomes of the classical keys: a chain that never had a classical account key answers that question by not having one, and its row records the answer under the label "No classical key".
- All nine chain pages now draw "The design, in one diagram". Seven diagrams were written for the chains that had none and Ethereum's page takes one the site already had, so every chain with a page of its own has a picture of its design beside its graded cells.
  - Algorand — the rekey to a Falcon-1024 Quantum Account, and the rekey back and the close-out that return signing authority to the Ed25519 key.
  - Aptos — the authentication key rotating in place while the address, derived from the account's first key, does not; with what the account may rotate to and what a MultiKey account gives up.
  - Canton Network — which keys move to ML-DSA-65 and which parts do not: the namespace root key, transaction-view encryption and a node on an encrypted private key store.
  - Zcash — which pool NU8's post-quantum transparent addresses reach, beside Sapling, Orchard and Ironwood's quantum-recoverable notes.
  - Nervos (CKB) — the opt-in SPHINCS+ lock script, from its deployment to the addresses that use it, and the classical 3-of-5 secp256k1 multisig that can replace or freeze it.
  - Abelian — what authorises a spend at a full-privacy address and at a pseudonym address, with the amount encryption, beside the Blanc Fork's roadmap entry.
  - QRL — the XMSS proof-of-work mainnet and the ML-DSA-87 proof-of-stake testnet of QRL 2.0, side by side.
  - Ethereum — the validator key registration before the fork and the switch at it, the diagram the Blockchains row already carried. The other Ethereum diagram, which draws EIP-8530's STARK aggregation, is not placed there: All Core Devs Consensus #194 made PQ Orbit, which removes the dependency on proof aggregation, Izar's lead change on 22 December 2026.
- Each diagram states only what its chain's row and the references that row cites already say, and carries a caption, a text description and the references it restates, as every figure on the site does.
- A chain's own page now shows the "Ready for users" checklist its row holds, rendered from the same block the Blockchains page draws, so one checklist is never described in two ways. The "n of m" badge stays on the Blockchains table alone, where it exists to fold the list into a cell that has no room for it.

### Fixed

- Blockchains, Bitcoin — the competing Bitcoin proposal is Hashstone, not Hashcover. Its authors revised and renamed it on 19 December 2026 as "Hashcover with the addition of P-521", five days before the row was last dated, and the row said that design had "no P-521" while the word Hashstone appeared nowhere in the data. The accounts cell and a new dated detail now say that Hashstone adds secp521r1 Schnorr verification to Hashcover's P2MR and SHRINCS opcode, that it keeps standalone secp256k1 usable in P2MR where Waystone requires secp521r1, SHRINCS or a hybrid of them, and that its draft BIPs are open only in the proposal's own repository. The accounts level stays `planned`: a rival draft at the same maturity does not move what Bitcoin itself has activated.
- Blockchains, Bitcoin — the row no longer places only one design's drafts. It said Waystone "has no BIP of its own, no code and no activation date published" and then named Hashstone's repository, from which a reader could infer that Hashstone was ahead on BIPs. Neither design has a BIP in the BIPs repository and neither has published an activation date: the flag-byte mechanism Waystone uses is specified in the CHECKSIGMUX draft, which another group keeps in a repository of its own with no reference code, and Hashstone's draft BIPs, which do carry reference code and test vectors, sit in a fork of the BIPs repository. A new dated detail adds that the Hashstone authors opened a Bitcoin Core implementation on their own fork of Core on 22 December 2026 — two open pull requests, neither in Bitcoin Core itself — and that the Waystone authors had published no implementation of their own as of 24 December 2026. The accounts level stays `planned`: an unmerged pull request on a third party's fork of Bitcoin Core is not Bitcoin Core.
- Blockchains, Abelian — the row names what it signs with. Its PQ schemes cell read "none" and its Signatures today cell "not stated", beside the `■ In production` badge on accounts, so the table said that the chain graded highest on this site for post-quantum accounts uses no post-quantum scheme; both now name Abelian's own lattice signatures, with Kyber768 round 3 for amounts, and the Blanc Fork's Falcon and SPHINCS+ as planned. The milestone is the 2027 the project now publishes, marked TBC as the project marks it, and a new detail gives what its roadmap says and what it does not: no activation height and no release. The accounts level is unchanged at `production`.
- Blockchains, Abelian — the custody criterion no longer says no MEXC delisting notice was found. Abelian's own site now says MEXC is delisting ABEL and tells holders to withdraw before 22 January 2027, which retires a search dated 15 December; the criterion cites that page, and says that MEXC's own notice of the delisting was not read. The criterion stays `not found`, because a delisting is not an exchange that supports the coin.
- Blockchains, Zcash — the Signatures today column names Bonsai. The row has read `production` on accounts since NU8 activated on 17 December 2026, yet the column listed only ECDSA, RedJubjub and RedPallas, so the one chain on the page signing transparent transactions with a post-quantum scheme appeared to sign with nothing but classical ones. Six rows already name a live post-quantum scheme there, Algorand and Nervos among them, and Nervos's lock is opt-in too. The level and every figure in the row are unchanged.

## [v0.3.0] - 2026-12-24

### Added

- Blockchains — eleven rows, taking the page from ninety chains to a hundred and one: ArcBlock, IoTeX, THORChain, Conflux, HSK Chain, Decred, Arweave, Kite, MegaETH, Manta Pacific and Katana.
  - ArcBlock, accounts — `live`. The main chain has carried ML-DSA-65 and SLH-DSA-SHA2-128s accounts since node release v1.33.12 on 5 December 2026, and ArcBlock published the first transfer under each scheme and the first Ed25519 to ML-DSA-65 account migration. Those transactions are its own and no use by anyone else is cited, which is what separates live from in production; its wallet update has not shipped.
  - IoTeX, accounts and consensus — `planned`. IIP-64 would add a post-quantum verifier precompile, a key registry and a new transaction type for accounts, and IIP-66 would stage all 36 consensus delegates through ECDSA and XMSS dual-signing to post-quantum-only signing. Both are drafts, the precompile is merged behind a fork gate that is not set, and IoTeX states that none of these rules are active on mainnet.
  - IoTeX, TLS transport — `live`. The node's peer links move to go-libp2p v0.52 with TLS 1.3, the X25519MLKEM768 hybrid group and an anti-downgrade guard that ships off, so a node still offers the classical handshake unless its operator turns it on, merged on 15 December 2026 and carried by no release.
  - THORChain, accounts and consensus — `planned`. Open merge requests on its own repository would add opt-in ML-DSA-65 accounts with a migration, and move validator signing to ML-DSA-65 with in-place key rotation. Nothing is merged and no date is published.
  - THORChain, TLS transport — `live`. The peer layer moves to TLS 1.3 only, dropping the classical Noise handshake rather than keeping it as a fallback, which lets the handshake negotiate X25519MLKEM768; merged on 21 December 2026 and carried by no release.
  - Conflux, accounts and consensus — `planned`. Its roadmap of 9 December 2026 targets post-quantum ERC-4337 wallets on eSpace by mid-2027, a native account system and the migration of proof-of-stake consensus within 2028, and 2029 for the whole migration. A dedicated testnet is to compare ML-DSA-44, Falcon-512 and SLH-DSA-SHA2-128s, and its launch date has not been announced.
  - HSK Chain, accounts and consensus — `none`. HashKey Group's announcement of 21 December 2026 says it is exploring quantum-resistant signatures, and names no algorithm, no date and no milestone, and cites no proof of concept.
  - Decred, accounts and consensus — `none`. Its one post-quantum change, announced in January 2022, protects the privacy of coin mixing with a key-encapsulation mechanism, which signs nothing; the consensus signature types are still three and all classical.
  - Arweave, accounts and consensus — `none`. Its founder published a direction towards hash-based wallet signatures on 12 December 2026, on a personal account, with no scheme and no date; the foundation's own blog carries nothing on the subject.
  - Kite, MegaETH, Manta Pacific and Katana, accounts and consensus — `none`. Each row names the stops the search made: the project's own documentation or blog index and its own X account, read on 23 December 2026.
- Blockchains, ArcBlock — an "Old keys" answer of **Revoked**: migrating is an opt-in transaction the chain verifies with both the old and the new key, after which the old key retires immediately. The new account has a different address, and what continues is the old address, which keeps routing transfers to the new one.
- Oracles — six rows, taking the page from five oracles to eleven: DIA, UMA, Tellor, SEDA, Stork and Flare FTSO.
  - Flare FTSO, status — `planned`. Flare's post of 14 December 2026 moves its data providers' signatures to post-quantum schemes by Q2 2027, starting with ML-DSA and SLH-DSA verification precompiles, with both signature kinds accepted for a transition period.
  - DIA, status — `none`, searched 23 December 2026.
  - UMA, status — `none`, searched 23 December 2026.
  - Tellor, status — `none`, searched 23 December 2026.
  - SEDA, status — `none`, searched 23 December 2026.
  - Stork, status — `none`, searched 23 December 2026.
- Oracles — a new gap: three of the new rows rest on a single key, DIA's authorized signer on Cardano, SEDA Fast's one stored signer and Stork's one signing address on Base. A level says whether a plan exists, not how many keys an attacker would need.
- Oracles, Flare FTSO — the row names a classical dependency Flare's plan does not mention: the fast feeds check a provider-selection proof on BN254, the curve the Ethereum Foundation said on 6 December 2026 to treat as insecure even against classical attackers. Breaking it alone would not forge a price, because the provider's ECDSA signature is still required; what it could weaken is the fairness of the selection.
- Blockchains, Rank — fifteen more rows carry a market-cap rank, so the column shows a figure on 66 of its 101 rows instead of 51: Arbitrum, Optimism / Superchain, Mantle, ZKsync Era, World Chain, Gnosis Chain, Unichain, Pi Network, Conflux, THORChain, Arweave, Decred, Nervos (CKB), Kite and zkLighter. The ranks are as of 24 December 2026, and the table's order follows them, so fifteen rows also move up the page.
- Blockchains, Rank — a row may now take the token of the protocol that launched the chain, even when the chain charges gas in another asset: Unichain takes UNI, World Chain WLD and Gnosis Chain GNO, as Polygon PoS and Starknet already did.
- Blockchains, Rank — the thirty-five rows that stay unranked are of two kinds: the chain publishes no asset of its own, as Base, the Lightning Network and the Liquid Network do not, or it publishes one that sits below the market's top 200, as MegaETH, Katana, Manta Pacific, HSK Chain, Celo and Berachain do. The cell reads `unranked` in both cases and does not say which.
- Blockchains, Sei — a TLS transport cell, `planned`. Draft SIP-9, created on 23 December 2026, would carry Sei Giga's peer traffic over three mutually authenticated TLS 1.3 connections, and it is the only transport proposal on the page that is post-quantum only rather than hybrid: the handshake offers the ML-KEM-1024 group and nothing else, and the server must reject a classical or hybrid alternative. The level follows BNB Chain's, the page's other draft transport proposal; `testing` was rejected because that level covers released software not yet switched on, and the client carrying the code has no release.

### Changed

- Gaps, "Transport runs ahead of signatures" — the figure moves from four of ninety chains to six of a hundred and one, and the paragraph that names the cells the gap was written from now names IoTeX and THORChain alongside Filecoin, Fraxtal, the Internet Computer and World Chain.
- Gaps, "Accounts move before consensus" — the figure moves from twenty-one of ninety chains to twenty-two of a hundred and one, because ArcBlock has live accounts and no published consensus plan.
- Blockchains, THORChain — the chain now has a row of its own, so the Cross-chain bridges row is no longer the only place it appears. The bridge row grades the Asgard vault committee's threshold signatures; the chain row grades THORChain's own accounts, validators and transport, and each links to the other.
- Oracles — the page no longer defines an oracle as a signer network. It says that most of the rows graded here are one, and names the two that are not: UMA, which checks no signature on its data and rests on bonds and a token-holder vote, and Flare's FTSO, which is enshrined in its own chain. The line that describes the category in every page's menu follows: it read "Oracle networks, whose quorums sign the data chains accept" and now reads "Oracle networks, and what authorises the data chains accept from them".
- Oracles — the first gap said three of five oracles have no published post-quantum plan. It now says eight of eleven, and names the scheme each one still rests on.
- Oracles — the paragraph that leaves cross-chain messaging layers out now gives the two reasons that hold for every row on the page: LayerZero and Wormhole each relay state that is already on another chain, and the quorums that attest it are graded on Bridges.
- Flare appears in two categories. The Blockchains row grades its account and consensus keys; the Oracles row grades the FTSO data providers' signing keys, and each row says which keys it grades.
- Cross-chain bridges, THORChain — the row said the work was unmerged and that the classical Noise handshake remained the fallback. One of the seven merge requests was merged on 21 December 2026, and it makes transport TLS 1.3 only, so Noise is no longer offered. Both statements are corrected, and the row now agrees with the Blockchains row, which grades the same change. The level stays `research`: the merged change is peer-to-peer transport, and no proposal names a scheme for the Asgard vaults that sign on external chains.
- Rollup proofs, ZKsync (Airbender) — the Ethereum verifier moves from `planned` to `live`. Matter Labs said on 23 December 2026 that ZKsync Era and its own Prividium chain now check a second, entirely hash-based proof on every batch they settle. The BN254 proof is not retired and both proofs must accept a batch, so what changed is that breaking BN254 alone no longer settles an invalid one. Retirement waits on an external audit and a formal-verification assessment, expected in the first quarter of 2027.
- Rollup proofs — the category stated that a second hash-based proof alongside the BN254 one was the near-term mitigation to watch for. It now says ZKsync is the first to report it running, and leaves Aztec Oxide as the one still to watch.
- Rollup proofs, ZKsync (Airbender) — the row names what the announcement does not cover: transaction signatures are untouched and follow Ethereum's own roadmap, each chain operator chooses when to upgrade, and a proof of correctness does nothing for the confidentiality of a private chain's traffic. It also says that the two-proof verifier is published on a branch whose last commit predates the announced dates, while the repository's main line still wraps a single BN254 verifier.
- Rollup proofs, ZKsync (Airbender) — the row states the limit of the result. Requiring both proofs protects soundness, and it holds only while the keys that can replace the verifier hold, which are classical ECDSA: no chain administrator can drop the hash-based proof, but a protocol upgrade can. Requiring both also makes settlement only as available as the weaker proof, and an external audit and formal verification assessment are still to come.
- Rollup proofs, ZKsync (Airbender) — the "100 bits of provable security" Matter Labs quotes is now reported as a classical figure rather than a post-quantum one, on the authority of the Ethereum Foundation's own calculator, which says it measures the interactive proof before the Fiat-Shamir step and that the correspondence differs for quantum adversaries. No soundness regime is named and no report has been published for these parameters, so the figure cannot be checked against the calculator it cites, and no quantum figure has been published.
- Blockchains, XRP Ledger — consensus moves from `none` to `planned`. Ripple and the XRP Ledger Foundation published a target on 23 December 2026 for post-quantum signatures covering validators, which protect consensus and the connection between servers, ready for a validator vote by the end of the first quarter of 2027. The cell was `none` because validators and consensus were being assessed with no scheme or date; a date now exists, and no scheme for the validator signatures does.
- Blockchains, XRP Ledger — the milestone moves from "2027 priority; detailed plan by end-2026" to the end of the first quarter of 2027 for a validator vote, with the mainnet transition through 2027. The row also records that the detailed plan slipped: it was promised by the end of 2026 and is now expected in January 2027.
- Blockchains, XRP Ledger — the accounts cell says what was tested rather than that something was. Four post-quantum signature algorithms ran on AlphaNet, ML-DSA among them, across six transitions with no network reset, and the hybrid prototype ran on Devnet. The level stays `testing`: both are experimental networks.
- Blockchains, "Consensus without a plan or a date while accounts move" — the XRP Ledger leaves this list, which now names Stellar, Stacks, Aptos and Avalanche.
- Blockchains, ZKsync Era — the consensus cell said the Airbender prover is described as post-quantum. It now says a hash-based proof is checked on every batch beside the BN254 one, and states in words that a prover is not a block signer. The level stays `partly-live`: sequencing and settlement still depend on Ethereum with no plan published.
- Blockchains, Sei — the row carries the throughput Sei Labs published on 23 December 2026, beside the cost figures it already carried. About eighty thousand post-quantum transactions per second unbatched, peaking at 81.7 thousand, and about two hundred and sixty-five thousand with sixteen transactions under one signature, on a private cluster of forty validators across five regions. No benchmark report has been published, and the row says so.
- Blockchains, Starknet — the consensus cell says what the proposed Starknet L1's consensus would be, and the answer is not a signature: proof-of-work merged-mined with Bitcoin, with no validator set and no consensus signature to replace, and a finality rule whose safety property Starknet says it proved in Lean. The cell previously named the proposed chain and its dates without saying how it would reach agreement. The level stays `planned`: the binding vote and the whitepaper are both still to come.
- Blockchains, Aptos — the ML-DSA-44 feature flag is switched on for devnet, where the row said it was switched on nowhere. The flag read enabled on devnet and disabled on mainnet and testnet on 24 December 2026, against disabled on all three on 21 December. The accounts level is unchanged at `live`, which it holds for SLH-DSA on mainnet.
- Every category table — a row's name opens that row's details on the same page. It used to leave the site for the project's own website, which took a reader off the tracker at the click they make most; that website is now cited in the details, beside the project's X account and blog, so no link is lost. Five rows that had nothing to detail draw a section again, carrying their website: HTX, Bitstamp, Poloniex, OCI Vault and Privacy Cash.

### Fixed

- Blockchains, Solana — SIMD-0772 is no longer described as an open pull request. It was merged into the proposals directory at 16:07 UTC on 23 December 2026, and the file on `main` is still Draft with three feature entries, each the literal `<feature-key>`; the row said "pull request opened 16 Dec 2026". A new detail says that none of the three proposals behind Solana's February 2027 dates is accepted, because a feature key is what acceptance assigns, so a merge is not an acceptance. The accounts and consensus levels stay `planned`.
- Blockchains, Solana — the edgenet test cluster's lifetime. The row said the cluster's own page gave it a seven-day time to live from 17 December; the cluster was recreated on 23 December 2026 with a new genesis hash and a fourteen-day time to live, which runs to about 6 January 2027. The row now states, rather than attributes to Anza, that a v2 transaction signed by an ML-DSA-44 key needs no Ed25519 fee payer there, because the cluster's own status file enables typed v2 signatures at genesis. It also separates Anza's private eight-validator prototype from edgenet's eight public nodes, which are different clusters of the same size.
- Assumptions, Guidance, Glossary, Quantum computers and the lesson "The threat" — NIST's 2030 and 2035 dates now say whom they bind. Five places gave the deprecation and disallowance dates with no scope, and the pages said only "NIST deprecates ECDSA, EdDSA and RSA after 2030 and disallows them after 2035"; a reader could carry that onto Bitcoin or Ethereum, whose rows on the same site give no date at all. The dates are unchanged: each sentence now adds that the status governs NIST's own standards and guidelines, which bind US federal systems and the products validated against them, and the lesson says after its three agency bullets that none of these dates binds a blockchain.

## [v0.2.2] - 2026-12-23

### Fixed

- Blockchains, Solana — SIMD-0759 entered the proposals directory on 17 December 2026, not 18. The commit that added the file is dated 17 December at 16:24 UTC. The proposal's status, its unassigned feature key and everything else the row says about it are unchanged.
- Blockchains, Bitcoin — the accounts summary said the Waystone output's prefix byte selects "secp256k1, P-521 or SHRINCS keys and hybrids of them", which listed a standalone secp256k1 option the design does not offer. The row's own details say there is none, and that this is what makes an address in the new output safe against a weakened secp256k1; the diagram caption and the diagram description say the same. The summary now reads "a prefix byte selecting the key type, with no standalone secp256k1 option", and the supported combinations stay in the details, where one of them is secp521r1 alone.

## [v0.2.1] - 2026-12-23

### Changed

- Blockchains, Ethereum — the leanSPHINCS parameters in the accounts cells, after EIP-8141 revised all of them on 20 December 2026. The public key is 40 bytes, a 20-byte seed followed by a 20-byte tree root; its signature is 6,772 bytes; its built-in verifier costs 23,500 gas, which is also what the cell on the intrinsic-cost change of 18 December now records; a standard key is specified for at most 130,687 signing requests and an automated key for 33,981,680, and neither the verifier nor the protocol counts them; and the key the verifier checks is the public key itself, where the earlier draft hashed it. The cells carried the previous figures under their own date of 11 December, which is what they specified then.
- Blockchains, Ethereum — consensus. PQ Orbit is Izar's lead change, scheduled at All Core Devs Consensus #194 on 22 December, which also agreed to stage Izar in two upgrades and left PQ Orbit's final parameters and the Izar activation date open. The cell followed the call of 16 December, which recorded the choice between PQ Orbit and PQ Gasper as open.
- The leanXMSS registration key size in two further places, after the same revision carried it from 36 to 40 bytes:
  - Permissioned ledgers, Hyperledger Besu — the post-quantum registration requests carry 40-byte leanXMSS keys.
  - The validator registration diagram — a validator's withdrawal address commits 80 bytes of post-quantum material, a 40-byte leanXMSS public key and 40 bytes intended for VRF data.

## [v0.2.0] - 2026-12-23

### Added

- Blockchains — a third column, **TLS transport**, the layer the provider pages already carry. It records a post-quantum key exchange on a chain's own connections, and it is written only where a chain has published something: a blank cell means nothing was recorded there, never that nothing was found. It is shown but not counted in a row's summary, because a key exchange protects a connection and not the keys.
  - Filecoin — live. Lotus's QUIC and TLS connections already use a hybrid key exchange with ML-KEM-768, and Filecoin's own table says Lotus and Forest both do; the hybrid libp2p Noise handshake is not shipped.
  - Fraxtal — live, on the public endpoints including the Fraxtal RPC, and not on the chain's own peer-to-peer links.
  - Internet Computer — live, on the links between nodes, through a merged dependency change that puts the hybrid group first in the TLS library's default. Its accounts and consensus cells are unchanged and still have no published plan.
  - World Chain — partly live, on its connection to its own remote signer, which prefers the hybrid group on both transports; it is partly live because remote signing is optional, and a node that signs locally opens no such connection. It protects the traffic on that link and none of the signatures travelling over it, and the fact returns here from the consensus cell, where it had rested on a reference that did not mention it.
  - BNB Chain — planned, for BEP-708, a draft for the peer-to-peer transport that is still unmerged.
- Gaps — a nineteenth gap: transport runs ahead of signatures, and the two defend against different attacks. A key exchange protects traffic recorded today from later decryption and is no defence against a forged signature, so a shipped transport cell is not a step towards post-quantum accounts. The gap counts the shipped cells from the data and says that the column is sparse.

### Changed

- Blockchains:
  - Zcash — accounts, live to in production, on a count of version 7 transactions measured on Mainnet.
  - Sei — consensus, no plan to planned, after SIP-5 was rewritten to cover validator keys and set to Final; the accounts cell now says the proposal is Final rather than a draft, and both cells say the implementation still generates Ed25519 keys only.
  - Hyperliquid — accounts, no plan to testing, on a testnet key that signs beside an address's existing one, with a reference client in Hyperliquid's own GitHub organisation. Consensus keeps no plan: a technical proposal is promised for the first quarter of 2027 and names no scheme.
  - XDC — accounts, no plan to research, after XDC said seven signature approaches run on eight devnets, ML-DSA-44 for wallets among them. No devnet could be reached and the project's own branch puts wallet signatures outside its scope, so the row records the claim and says what was not confirmed.
  - Avalanche — consensus, no plan to planned. ACP-312, opened as a draft on the Avalanche Foundation's own repository on 22 December 2026, would allow ML-DSA staking keys, and the proposal says that key also signs the blocks a node proposes. It carries no activation date and states that no reference implementation exists.
  - Ink, Unichain, World Chain and Ronin — no level change on either layer, and the deadline they quote has moved by nine years. Three of them said OP Labs would deprecate ECDSA accounts across the Superchain by January 2036; OP Labs rewrote that roadmap on 16 December 2026, and the rows now give its 2027 protocol target, its 2029 wallet-migration target and the scheme it names. All four stay at no plan, because an upstream roadmap is not a chain's own plan and none of these four has published anything adopting it.
  - World Chain — consensus, no level change, and the proof system the cell described no longer exists. Upstream removed it on 14 December 2026, the day after the row was last published, so for nine days the site has named a Nitro enclave and an on-chain verifier that had already been deleted; the cell now says the dispute games are OP's permissioned games, type 1, and puts the retired mechanism in the past tense. Its reference is pinned at the same commit upstream's own historical note gives as the archive, so what was true before stays checkable.
  - World Chain — consensus, no level change, and the cell now names the chain's own two consensus drafts. WIP-1005 of 20 May 2026 records a permissioned Cannon fault-proof system, and WIP-1008 of 13 July 2026 would add a WLD-staked overlay signing BLS attestations; the cell says both are drafts of its own, both classical, and that neither document contains the word quantum. A row reporting only its upstream's roadmap read as though the chain were doing nothing about consensus, when it is designing it and has not chosen post-quantum.
  - Internet Computer — consensus, no level change. The cell now quotes what DFINITY's founder published on 18 December about replacing the governance and subnet keys with a double signature, and says that it names no scheme, carries no date and sits on a personal account.
  - Cronos — accounts, no plan to planned. Cronos published that accounts are "a separate track" that follows Ethereum, and that it will adopt EIP-8141 frame transactions "as it's finalised". Fraxtal already carried planned on the same commitment to the same proposal, so the site was grading one proposal two ways on two rows. The test is whether the upstream mechanism is named, not whether it is final.
  - Ethereum Classic — accounts stays at planned, and the row is rewritten. It said two draft proposals, "neither merged nor dated"; three ECIPs merged as drafts on 19 December 2026, each carrying its own creation date. ECIP-1133 adopts EIP-8141 frame transactions, whose two protocol verifiers are secp256k1 and the hash-based leanSPHINCS, so an account can change scheme without a new transaction format. The row gains what the plan says of keys that never move — migration is opt-in per account, an address's ECDSA key can be disabled, signatures that contracts check are not covered, and a protocol-wide disablement is not proposed — and the first half of 2027 as a stated priority. It stays at planned because no client implements either fork on Ethereum Classic and no activation is scheduled.
  - Stacks — accounts stays at testing, and the scheme named in its parameters was wrong. The post-quantum vault deployed to testnet on 16 December 2026 uses LMS, standardised in NIST SP 800-208; the row named the Lamport one-time signature of the earlier sBTC test instead. Two different hash-based schemes in two different artefacts had been collapsed into one field.
  - Litecoin — accounts and consensus both stay at no plan, and the row now records a plan. One was published on 21 December 2026 and shared the same day by Litecoin's own account, but it moves no account signature: ordinary spends are to follow whatever approach Bitcoin settles on, and MWEB gets an exit-only fallback that reveals amounts in order to protect the supply. No scheme, component or date is named, which is what the level means.
- About page — the "Other trackers" list gains the Blockchain Quantum Readiness Index, carrying the caveats that site states about itself: that it is still being reviewed and refined, that its reports may include incomplete or incorrect coverage, and that they are AI-assisted. The PQ Tracker entry loses its count of 73 blockchains rather than having it corrected to the 84 that tracker now reports, because a third party's count goes stale in weeks and the other entries carry none. An unverified claim about how many levels that tracker uses went with it.
- Privacy protocols:
  - RAILGUN — a reported move from BN254 to the BLS12 family is now in the row, with the staker vote not held and no timeline published. Both layers keep no plan: BLS12 curves are pairing-based, so the move changes the curve and not the quantum exposure.

### Removed

- References — the news report that the Aptos consensus cell once rested on. That cell was never wrong: it attributed the hope to the chief technology officer and marked it as media. But the row now cites the article the report was reporting, which anyone can read, so nothing cites the report and the references page would otherwise tell readers a citation is coming that never is.

### Fixed

- Blockchains — four rows said no post-quantum plan was found on a date after the plan had been published. In each case the plan was on a channel the search did not open, and the row now says so.
  - Filecoin — accounts and consensus, both no plan to planned. The row said "no post-quantum plan or FIP found (searched 2026-12-13)"; Filecoin had committed on 11 December 2026 to being fully quantum safe by the end of 2027, with accounts in the first phase.
  - Fraxtal — accounts, no plan to planned. The row said "no Fraxtal post-quantum plan was found (searched 2026-12-18)"; Frax had committed on 7 December 2026 to adopting Ethereum's frame transactions as soon as they are ready.
  - Pharos — accounts and consensus, both no plan to research. The row said no plan or proof of concept was found; Pharos had reported on 4 December 2026 a proof of concept that passed internal validation in November, with a devnet still to launch.
  - Mantle — accounts, no plan to research. The row said "no Mantle post-quantum source found" and cited a news report instead; Mantle's own article of 3 December 2026 says the same things the report did, and is now the source.
- Blockchains — three consensus cells said no post-quantum plan was found when the project had published one that leaves these keys out. They move to not covered, the first use of a level the site has always defined, and each cell now names the plan and says which layer it excludes. Not covered sits in the same no plan band as none, so the bands, the colours and the Gaps figures are unchanged; what is new on the page is a Not covered segment of three in the table's overview.
  - QANplatform — consensus, no plan to not covered. QAN settled its consensus client by selecting Lighthouse and chose to keep its post-quantum logic outside it, in XLINK; its validators are enrolled and started on BLS keys.
  - Mantle — consensus, no plan to not covered. Mantle's plan stages the multisig that controls contract upgrades and names no key that posts blocks.
  - Fraxtal — consensus, no plan to not covered. Frax's plan names the accounts, the upgrade multisig and the DVN attestations, and not the sequencer or batcher keys.
- Blockchains — two more rows were wrong about what their own sources say, in opposite directions.
  - SKALE — consensus, no plan to planned. The row said "no post-quantum plan for SKALE's consensus or node keys was found (searched 2026-12-18)"; SKALE's manifesto of 7 December 2026 puts post-quantum consensus, a post-quantum bridge and a post-quantum committee key in phase 4, timed Q4 2027 to Q1 2028. The row's search read the repositories and not the blog.
  - Cellframe — consensus, no plan to live. The row said "the validators' signature scheme is not published". It is published: the manual tells a Backbone master node to create its block-signing certificate with sig_dil and says CRYSTALS-Dilithium is recommended. The cell keeps what that does not establish — the scheme is recommended rather than enforced, the chain configuration pins no signature type, classical ECDSA is still in the node's type list, and nobody has read the chain to see which schemes live blocks carry, which is why the level is live and not higher.
- Blockchains — Pharos, the scheme of each validator key. The row said the documentation names no signature scheme for either key. It does, in the tool the validator pages point to: the domain key is Prime256v1 and the stabilizing key is BLS12381.
- Blockchains and Gaps — Zcash's ZIP 2005: the site said funds left in the Sprout, Sapling and Orchard pools become "permanently unspendable" once those protocols are switched off. The ZIP is conditional, and the pages now use its words: those funds "would not be" recoverable and "would be inaccessible after their respective protocols are disabled".
- Blockchains — Hyperliquid's accounts cell carried two level keys in the data, a stale "none" above its "testing". Every parser keeps the last, so no page was wrong; the stale line is gone.
- Blockchains — a re-search of six rows that claimed no plan opened the channels the earlier checks had not, and found that four of them were missing something their projects had already published or said.
  - Cronos — the row cited only the code repository, and the chain's newsletter had carried a rollout order a month before the row's search date: a testnet with ML-DSA-65 keys beside Ed25519, then measurement, then a mainnet upgrade at which every validator keeps its existing key. The newsletter had moved host, and the old address answers with a content-delivery misconfiguration rather than a block, which an earlier check had read as a refusal.
  - Plasma — the accounts cell said the documentation does not name the scheme. The node-operator pages name BLS12-381 for validator keys and secp256k1 for a node's peer identity, which is not an account key. Both layers stay at no plan, and the cell now says which key each scheme protects.
  - Midnight — the row's own date and its accounts cell disagreed by a day, and a merged draft of 18 December 2026 specifying X-Wing for shielded note encryption was not recorded. It covers encryption rather than spending authorisation, so it moves neither layer, and the row now says so instead of leaving a reader to infer it.
  - Ronin — the accounts cell said it was searched on 13 December while the row and its consensus cell said 22 December, so the row disagreed with itself about when it was last checked. The consensus cell also read as asserting that Ronin is not in the Superchain; no Ronin page states it either way, and the cell now says that, citing the one thread in which Ronin discusses the Superchain at all.
  - Litecoin — a recorded absence of an X account was wrong: the project links one from its own homepage. The page renders in the browser rather than on the server, so the fetch that recorded the absence had seen nothing at all. An absence written from a JavaScript-only page records a failed render, not an absence.

### Build

- A category may declare a layer optional, which is how a column can exist with most of its cells empty. A row with no cell for such a layer is no longer reported as a gap, and an absence level in one — no plan, not covered or not applicable — is refused outright, so an unresearched row stays a blank that claims nothing.
- The Gaps page can count the chains that have shipped a post-quantum key exchange on their own connections, as it already counts the chains and the chains whose accounts run ahead of their consensus. A gap states no figure of its own.

## [v0.1.0] - 2026-12-22

### Summary

The first published version is the site as it stands on 22 December 2026, two weeks after the first commit of 9 December. It publishes 69 static pages built from the JSON data: 21 status categories holding 321 rows, with every level cited from one of 1,922 sources. Nothing was released before it, so this entry is an inventory of what the site contains, and every later release is read against it.

### Added

- **Status tables for 21 categories, 321 rows in all.** Each row rates one project per layer on a nine-level scale, and every level other than none, not covered and n/a cites a published source.
  - Networks: Blockchains (90 rows), Bitcoin layers (6), Rollup proofs (12), Permissioned ledgers (3), Privacy protocols (9).
  - Cross-chain and data: Bridges (23), Oracles (5).
  - Assets and staking: Stablecoins (7), Wrapped assets (6), Staking (17), Staking providers (5).
  - Wallets: Hardware wallets (16), Software wallets (18), Smart-contract wallets (10).
  - Custody, keys and exchanges: Custody (20), MPC wallets (10), HSM and cloud KMS (17), Software key management (4), Enclaves (14), Exchanges (19).
  - Transport and edge: CDNs and cloud edges (10).
- **The nine-level scale and the rules for reading it**, set out on the About page: what each level requires, how a level is assigned per layer, and why a dated "none" is a search that found nothing rather than a claim that no work exists.
  - Four colour bands, each level carrying a shape and a word as well as a colour, and its own texture in a chart, so no level is ever told apart by colour alone.
- **Home page:** where every category stands, a count per layer, and a "Dates to watch" list of the milestones closest ahead.
- **Guidance**, 15 rows of what standards bodies and governments have published, each deadline marked required, proposed or encouraged.
- **Timeline**, 209 dated announcements.
- **Gaps**, 18 gaps that cross categories, beside the gaps and takeaways each category table carries of its own.
- **References**, the 1,922 sources the rows cite, each with its publisher, its own publication date and the day it was read.
- **Search**, over the rows, the algorithms, the glossary, the lessons, the gaps, the guidance and the timeline.
- **Node upgrades**, the released and scheduled node versions that carry each chain's post-quantum work.
- **Bitcoin exposed keys**, the coins whose public key is already on the chain, counted from a dated chain read.
- **Learn:** seven lessons for readers without a cryptography background, a glossary of 102 terms offered as "?" help wherever a term appears, 24 algorithm pages with their security research, a page on what the classical schemes rest on, and a page tracking quantum hardware, estimates and deadlines.
- **About, Terms of use and Privacy policy**, and this changelog, with its own page in the About menu.
- 12 diagrams, each a static SVG with a caption and a text description.

### Security

- Every page carries a content security policy, and loads its styles, images, diagrams and both scripts from this site alone. It uses no web fonts and asks for nothing from another host.
- No cookies, no analytics, no tracking pixels, no form. The one thing kept in a browser is the theme a reader picks, under a single local-storage key, and choosing "Auto (system)" again deletes it.

### Build

- `build.py` turns `data/` and `content/` into the pages with the Python 3 standard library only, and then checks what it wrote: every internal link and fragment, every shipped file, every reference marker, and the policy on every page.
- `sitemap.xml` and `robots.txt` are written from the pages the build produced, never by hand. A page's `<lastmod>` comes from the data, never from the build day, so a rebuild that changed nothing moves no date.
- A test suite covers the data rules, the level rules, the page layout and the built pages, and the build refuses to write into a folder it did not produce.

### Documentation

- A README saying where each kind of data lives, and how to change a status, a level or a reference.
- A decision log recording every important choice with its date and who made it: the maintainer, an assistant default the maintainer accepted, or an assistant ruling under delegated authority.
