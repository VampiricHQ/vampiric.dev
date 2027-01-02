# Vampiric Icons 1.5.11

The five current Cloud choices have stills and four-second loops. Use `vampiric-cloud-static` for Static site hosting, `vampiric-cloud-hosting` for Server hosting, `vampiric-cloud-embedded` for Embedded DB and `vampiric-cloud-backend` for Server backend. Use the `vampiric-cloud-storage` chest for Vampiric Storage, the standalone web asset service. Existing integrations can keep the legacy Site identifier. The picker includes 15,310 icons with 60 Signature designs.

## 1.5.10

The four Vampiric Cloud services join the Signature family. Choose [Site](https://vampiric.dev/icons/?icon=vampiric-cloud-site), [Hosting](https://vampiric.dev/icons/?icon=vampiric-cloud-hosting), [Backend](https://vampiric.dev/icons/?icon=vampiric-cloud-backend) or [Storage](https://vampiric.dev/icons/?icon=vampiric-cloud-storage) to download a still or animated SVG. The website icons keep their existing names. The picker now has 15,308 icons, including 58 Signature designs.

## 1.5.9

[Ship it!](https://vampiric.dev/icons/?icon=ship-it) brings the Nightliner airship to release notes and deployment buttons. Use `vi-ship-it` for the still or add `vi-motion` to animate it. Search the picker for “blimp”, “Nightliner” or “ship it!”. The library now includes 15,304 icons, with 54 in Signature.

## 1.5.8

The [Hemocortex mark](https://vampiric.dev/icons/?icon=hemocortex), [Night tile](https://vampiric.dev/icons/?icon=hemocortex-icon) and [website icon](https://vampiric.dev/icons/?icon=hemocortex-site) now show Keep, a pink gatehouse with lilac towers. Choose **Animate icon** or add `vi-motion` to play Beacon. Over four seconds, the blood drop falls, two windows light up in sequence and the North Star spins. Reduced motion keeps the castle still.

Search for [original-hemocortex-skim](https://vampiric.dev/icons/?q=original-hemocortex-skim) to find the ringed drop, app tile and browser window with the Scan animation. The library includes 15,303 icons, with 53 in Signature.

## 1.5.7

The [Skim mark](https://vampiric.dev/icons/?icon=original-hemocortex-skim), [Night tile](https://vampiric.dev/icons/?icon=original-hemocortex-skim-icon) and [website icon](https://vampiric.dev/icons/?icon=original-hemocortex-skim-site) use a pink drop inside a tilted ring. Choose **Animate icon** or add `vi-motion` to play Scan. The ring sweeps up the pink drop and reveals three database layers. With reduced motion, the ring stays tilted and the North Star stays centred.

Search for [original-hemocortex-tidepool](https://vampiric.dev/icons/?q=original-hemocortex-tidepool) to find the previous mark, app tile and website icon with the Pulse loop. The first `original-hemocortex` and its tile remain available. The library now includes 15,300 icons, with 50 in Signature.

## 1.5.6

The [Tidepool mark](https://vampiric.dev/icons/?icon=original-hemocortex-tidepool) and [Night tile](https://vampiric.dev/icons/?icon=original-hemocortex-tidepool-icon) share a four-second loop. The North Star spins, the crown lifts and a pink drop falls through the database layers. The middle lights up cyan and the base bounces. Select **Animate icon** or add `vi-motion`. Reduced motion shows the original artwork.

Two transparent website icons join the Signature family. Use [vampiric-site](https://vampiric.dev/icons/?icon=vampiric-site) for the brackets on vampiric.dev and [vampiriccloud-site](https://vampiric.dev/icons/?icon=vampiriccloud-site) for the cloud and cursor on vampiric.cloud. The picker, ZIP and package now include 15,296 icons, including 46 Signature designs. All previous identifiers and still drawings remain available.

## 1.5.5

The [Vampiric Cloud mark](https://vampiric.dev/icons/?icon=vampiric-cloud) and [app tile](https://vampiric.dev/icons/?icon=vampiric-cloud-icon) now animate the bat cutout. In a four-second loop, the bat beats its wings three times and glides as the cloud rises. Select **Animate icon** in the picker or add `vi-motion` to use it on your site. The still files and reduced-motion appearance are unchanged.

## 1.5.4

The [Vamp CLI mark](https://vampiric.dev/icons/?icon=vampiric-cli) and its [app tile](https://vampiric.dev/icons/?icon=vampiric-cli-icon) have a new four-second loop. The terminal lights up and types `>_`. The vampire winks and leaps for a bite. A pink drop falls as the North Star spins. Select **Animate icon** in the picker or add `vi-motion` to use it on your site. Reduced motion keeps the familiar still artwork.

## 1.5.3

Search the [Signature archive](https://vampiric.dev/icons/?q=original-&family=Signature) for earlier logos. The existing `original-vampiric` now appears alongside `original-hemocortex`, `original-vampiric-cloud`, `original-vampiric-cloud-sky` and `original-vampiric-tech`. Append `-icon` to choose a Night tile. The picker, ZIP and package contain 15,294 names, including 44 Signature designs.

## 1.5.2

This patch updates `hemocortex` and `hemocortex-icon` to Tidepool. The cyan North Star sits in the top of a three-layer drop. Both the transparent mark and the app tile include still and animated SVGs that respect reduced-motion preferences. All 15,286 identifiers remain available, including `original-vampiric` and `original-vampiric-icon` for the first Web design.

## Downloads

Keep the bundled [notices](NOTICES.txt) with any redistributed set. The source drawings and family licenses are in the parent directory.

To refresh just the Cloud service marks, run `blood run tools/cloud_marks.blood -- /path/to/vampiric.cloud/brand/logo` at the checkout root with reviewed [public Cloud masters](https://github.com/VampiricHQ/vampiric.cloud/tree/main/brand/logo). This scales each 128-unit drawing onto the 24-unit icon grid. Normal builds use the committed copies.

Run `python3 site/library.py` at the repository root to regenerate the downloads. Update `VERSION` in that file and `ICON_PACKAGE` in `site/ecosystem/icons.blood` together for each new release. Verify the [site build](../../../site/README.md), hashes and complete offline picker before publishing. The Blood exporter reads the icons, stylesheet, catalog and notices from the ZIP. It expects ordinary DEFLATE entries with sizes in the local headers.

| File | SHA-256 |
|---|---|
| `vampiric.zip` | `c5fcfa0dd105901dc9662d2bf7d256815a7b0176c008a92077ec2d0256568e8e` |
| `vampiric-icons-1.5.11.tgz` | `44c19a4f401a11da83dbc6d4644b4b4a545c4f48e6bcf1f2d27c00dd62b20ad4` |
| `vampiric-icons-1.5.10.tgz` | `4c317f9f33909dbb3d8084884a0c860f53dc0e6465afa530b7ae31eb0c774a2a` |
| `vampiric-icons-1.5.9.tgz` | `796a1aed5158bf7d6284240b515d23634f7528410d342cbc028fda1d7bf42402` |
| `vampiric-icons-1.5.8.tgz` | `1ac5748a7ef2f8dbced058a5cfeccd4bf9450940d687fc51eb4957a33af92115` |
| `vampiric-icons-1.5.7.tgz` | `1afe5058e18e485a16a313a513d07ea9a232783ca6c62af997d1aafd3e59c693` |
| `vampiric-icons-1.5.6.tgz` | `0d97faa44f8bd4a702104461cf46f5bf8ffdb2143233d356d6d7fd5a90b90277` |
| `vampiric-icons-1.5.5.tgz` | `22a1affdd1b3be30384ea9b508dc154c05b091a577d42791ad2ad0621b6124e1` |
| `vampiric-icons-1.5.4.tgz` | `8d3d07373520d0e6712950c509be71745ffdfeaa41c56fcd28486efbdf798c28` |
| `vampiric-icons-1.5.3.tgz` | `6c77efddd593361b892f056abfa3535f95491d388b4e2c8a33b583b9b50dc328` |
| `vampiric-icons-1.5.2.tgz` | `3308df7f1954649ba9199def3c36935665fe4a07acb5fcdd7f3160416e199dd8` |
| `vampiric-icons-1.5.1.tgz` | `44a05bdf8700dc2eb62465e56c9a242aa4c0305ce2e7cd07aa5f5aef4590caa3` |
| `vampiric-icons-1.5.0.tgz` | `83950fdcb27fa62de8db1866b0968ed2fa0db2589950e1f5700eff19805e494c` |
| `vampiric-icons-1.4.0.tgz` | `12625929fb90a8b837abe3b5d620f024364f0cd6aeab8e6bf29856ced1eea222` |
| `vampiric-icons-1.3.0.tgz` | `af174f2094b4a0922a8a92a817decc6e9cf34c52d5a2eb7c5654b271baddb47e` |
| `vampiric-icons-1.2.0.tgz` | `a5f667a7ab57d50e7061064387dc337ba5d74e53bbcfc815c29d6ec17ccf2834` |
| `vampiric-icons-1.1.0.tgz` | `4e430f675b2cd1c77cbc54957eedda23563ba4844252000c533d71a039b57a30` |
| `vampiric-icons-1.0.0.tgz` | `abf7ac18186544ff48e12c716c03f4a40a1fd7f1c75f53528f9d9c7107260738` |
