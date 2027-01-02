---
title: Quickstart | I-install ang una mong research agent skill
description: Mag-install ng isang Kalaris Labs skill gamit ang skills.sh, subukan ang isang gawaing pag-check ng citation, at hanapin ang mga skill para sa iyong larangan.
keywords: [quickstart, install agent skills, citation verification, academic research]
---

<Note>
Isinalin mula sa English na pahina noong 2027-01-02, sa commit `8657330`. Kung magkaiba ang dalawa, ang [English na bersyon](/getting-started/quickstart) ang masusunod.
</Note>

# Quickstart: gamitin ang una mong research skill

Magsimula sa isang gawain at isang skill. Puwede kang magdagdag pa kapag nakita mo na kung paano ito ginagamit ng iyong agent.

<Steps>
  <Step title="I-install ang citation verification">
    Sa isang project na may bibliography, patakbuhin ang:

    ```bash
    npx skills add KalarisLabs/research-agent-skills --skill citation-verification
    ```

    Sa installer ng skills.sh, puwede mong piliin ang agent harness. Sa project na ito ito nag-i-install
    bilang default; gamitin ang `--global` kung gusto mong magamit ang skill sa lahat ng project. I-restart
    ang iyong agent kung nakabukas ito habang nag-i-install.
  </Step>
  <Step title="Subukan ang isang totoong research task">
    Buksan ang iyong agent sa project at itanong:

    > I-verify ang bawat reference sa `refs.bib`. Paghiwalayin ang mga confirmed, hindi tugma at hindi
    > ma-verify na entry, at ipakita ang scholarly record na ginamit sa bawat desisyon.

    Palitan ang `refs.bib` ng sarili mong reference file. Suriin ang mga binanggit na record bago gamitin
    ang resulta sa isang manuscript; ang kawalan ng tugma ay hindi patunay na walang ganoong papel.
  </Step>
  <Step title="Magdagdag ng mga skill para sa iyong larangan">
    Ilista ang lahat ng available na skill, at pumili ng isa pa na bagay sa susunod mong gawain:

    ```bash
    npx skills add KalarisLabs/research-agent-skills --list
    ```

    Tingnan ang [skills by discipline](/guides/by-field) para sa mga panimula sa ML, AI, biology, chemistry,
    medicine at physics, o [tingnan ang lahat ng 250 skill](/skills).
  </Step>
</Steps>

## Iba pang unang gawain

| Ang susunod mong gawain | Skill na i-install | Halimbawang request |
|---|---|---|
| Ayusin ang academic prose | [`unslop-academic-writing`](/skills/unslop-academic-writing) | “Ayusin ang introduction na ito sa sarili kong boses nang hindi binabago ang mga claim nito.” |
| Sumulat mula sa results | [`scientific-writing`](/skills/scientific-writing) | “Gumawa ng draft ng Results mula sa `results/` at sa mga figure sa `figs/`; markahan ang anumang kulang na ebidensya.” |
| Magplano ng systematic review | [`systematic-review-prisma`](/skills/systematic-review-prisma) | “Gumawa ng draft ng PRISMA 2020 protocol at screening plan para sa tanong na ito.” |
| Maghanda ng preprint | [`arxiv-submission`](/skills/arxiv-submission) | “Suriin ang LaTeX folder na ito para sa mga problema sa pag-submit sa arXiv.” |

Karaniwang pinipili ng agent ang skill batay sa iyong gawain. Puwede mong pangalanan ang skill kung gusto mong maging tiyak.
Para sa installation scope, suporta sa harness at iba pang paraan, tingnan ang [installation guide](/getting-started/installation).
