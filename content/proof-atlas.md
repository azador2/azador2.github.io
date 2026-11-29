---
title: "An Atlas of the Riemann Proof"
url: "/proof-atlas/"
description: "An interactive map comparing how broadly AI- vs human-proved theorems draw on different math fields, including the 2026 proof of the Riemann hypothesis."
summary: "An interactive map comparing how broadly AI- vs human-proved theorems draw on different math fields, including the 2026 proof of the Riemann hypothesis."
author: Tony Zador
ShowReadingTime: false
ShowPostNavLinks: false
ShowToc: false
ShowBreadCrumbs: false
comments: false
searchHidden: true
# Unlisted: reachable by link; kept out of every list, the RSS feed and the sitemap.
build:
  list: never
  render: always
sitemap:
  disable: true
---

{{< proof-atlas-page mode="dot" proof="rh" groups=`[{"label":"Found with AI","keys":["rh","ns"]},{"label":"Found by people","keys":["pfr","carleson","flt"]}]` summary="*Fields covered* is the effective number of fields a proof’s steps are spread over: 1 if every step lies in one field, N if the steps are spread evenly over N fields, and fewer than N if they are spread unevenly. *Dependencies across fields* is the share of links between steps (one step using another) that join two different fields. For Fermat’s Last Theorem and Navier–Stokes, steps were assigned to fields more roughly than for the other three, from the names of the Lean files they sit in." >}}Hover over or tap a circle to see which field it is. Faint circles are fields the chosen proof never visits. *Moving dot* walks through the proof’s steps in order; *Lines* shows all its jumps between fields at once.{{< /proof-atlas-page >}}

I have heard about the Riemann hypothesis since I started learning science. It was the holy grail of mathematical proofs, open since 1859. Many people thought proving it would take some deep new insight.

Even in October 2026, weeks after OpenAI made headlines with an AI-generated proof about the Navier–Stokes equations of fluid flow, Terence Tao said on a podcast that AI companies had surely spent far more effort on the Riemann hypothesis than they had disclosed but still could not touch it. He said something beyond current AI was needed and guessed that humans and AIs together might make further progress around 2050. In March 2026 he had said that a problem like this would probably need a new type of mathematics, or a new connection between areas of mathematics that had never been connected.

Five weeks after that podcast, the Riemann hypothesis fell to the mathematician Levent Alpöge working with Claude. As far as mathematicians can yet tell, the proof needed no new kind of mathematics. Alpöge and Claude took Tao's second route: they found a path through existing theorems from fields so far apart that few mathematicians know them all.

This looks a little like the brute-force approach that Deep Blue used to beat Garry Kasparov at chess in 1997. Deep Blue won by searching the tree of possible moves far deeper than any human could. Proving a theorem is a search of the same kind. Every theorem already follows from the axioms, so a proof is a path through a vast tree of possible arguments. The hard part is the search, which in mathematics runs wide as well as deep. A mathematician who knows a few fields deeply searches close to home, but an AI trained on the literature of every field can search across all of them at once.

That is what I kept hearing mathematicians, Tao among them, say about proofs found with AI: they range over more areas of mathematics than human proofs do. I am not a mathematician, but I thought it would be fun to see what that looks like.

So, with the help of Claude, I made this map of five proofs that have been written out in Lean, a programming language in which a computer checks every step. Two of the proofs were found with AI. One is Alpöge's proof of the Riemann hypothesis, which mathematicians are still working to understand. The other is OpenAI's Navier–Stokes proof, which shows that the fluid's speed becomes infinite in a finite time when an outside force pushes the fluid. For comparison, three were found by people: the polynomial Freiman–Ruzsa conjecture (PFR; Gowers, Green, Manners and Tao, 2023), Carleson's 1966 theorem on Fourier series, and Fermat's Last Theorem (Wiles, 1995).

Each circle is one of 35 fields of mathematics, defined by sorting about 30,000 highly cited papers by title and topic. Bigger circles hold more papers; fields whose papers often cite each other sit close together. A Lean proof is a chain of steps (definitions, lemmas and theorems) stored in files. Each file was sorted into a field from the file name and the names of the results inside, so every step lands in the circle of the file that contains it.

Does the map bear out what mathematicians said? Largely, particularly for the Riemann hypothesis. Its proof comes out on top on both measures in the bars under the map: it has steps in more fields than any other proof (12) and the highest share of cross-field links (29%), where a link is one step using another.
