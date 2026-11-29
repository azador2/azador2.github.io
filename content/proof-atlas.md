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

I kept hearing mathematicians, Terence Tao among them, say in interviews that proofs found with AI are broader than human ones: they draw on many areas of mathematics and jump between them in a way human mathematicians rarely do. I am not a mathematician, but I thought it would be fun to see what they meant.

So, with help from AI tools, I made this map of five proofs that have been written out in Lean, a programming language in which a computer checks every step. Two were found with AI. Levent Alpöge, working with Claude, proved the Riemann hypothesis, open since 1859. A computer has checked the proof, though mathematicians are still working to understand it. OpenAI showed that solutions of the Navier–Stokes equations of fluid flow can break down, with the fluid's speed becoming infinite in a finite time. Critics say this does not solve the Clay Millennium Prize problem about those equations, because the proof relies on an outside force pushing the fluid. Three were found by people: the polynomial Freiman–Ruzsa conjecture (PFR; Gowers, Green, Manners and Tao, 2023), Carleson's 1966 theorem on Fourier series, and Fermat's Last Theorem (Wiles, 1995), whose Lean version is still being written.

Each circle is one of 35 fields of mathematics, defined by sorting about 30,000 highly cited papers by title and topic. Bigger circles hold more papers; fields whose papers often cite each other sit close together. A Lean proof is a chain of steps (definitions, lemmas and theorems) stored in files. AI tools sorted each file into a field, based on the file name and the names of the results inside, so every step lands in the circle of the file that contains it.

Does the map bear out what the mathematicians said? Partly. The two AI proofs have steps in the most fields: 12 for Riemann and 11 for Navier–Stokes, against 10 for Fermat (whose count may rise as its Lean version grows) and 5 each for PFR and Carleson. But bigger proofs tend to reach more fields. The five range from about 300 steps (PFR) to about 15,000 (Navier–Stokes), so a fairer measure is one that does not grow with size: the share of a proof's links (a step using an earlier result) that cross from one field to another. That share is 29% for Riemann, but 16% for Navier–Stokes, inside the human range of 8% to 21%. So the Riemann proof stands out on both measures, while the Navier–Stokes proof is broad without jumping more often.

Why would breadth matter? Many mathematicians expected that the Riemann hypothesis would need a radically new idea. Instead, early readings suggest that the proof relies mostly on existing results from several fields. That is less strange than it sounds. In principle every theorem already follows from the axioms: a computer trying every possible argument would eventually find any proof, though it would need far longer than the age of the universe. What makes mathematics hard is the search. A new idea shortens the search, but so can a connection between distant fields, because it lets mathematicians apply one field's tools to another field's problems. Few mathematicians know more than a few fields deeply, so connections between distant fields are hard for them to find. An AI trained on the literature of every field, by contrast, can search across many of them at once. That may be how the Riemann proof came about: by connecting existing mathematics where people expected to need new mathematics.
