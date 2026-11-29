---
title: "Proof Atlas"
url: "/proof-atlas/"
description: "An interactive map of which fields of mathematics five computer-checked proofs draw on, including the 2026 proof of the Riemann hypothesis."
summary: "An interactive map of which fields of mathematics five computer-checked proofs draw on."
author: Tony Zador
ShowReadingTime: false
ShowPostNavLinks: false
ShowToc: false
ShowBreadCrumbs: false
comments: false
searchHidden: true
---

Which parts of mathematics does a proof draw on? This atlas answers that question for five proofs written out in Lean, a programming language in which a computer checks every step of a proof. Each step is assigned to one of 35 fields of mathematics, so a whole proof becomes a path across a map of the fields.

In 2026 Levent Alpöge, working with the AI agent Claude, proved the Riemann hypothesis, one of the most famous problems in mathematics. The steps of its Lean proof fall in 12 fields. By contrast, two other computer-checked proofs, a 2023 result in combinatorics by Gowers, Green, Manners and Tao and Carleson's 1966 theorem on Fourier series, each draw on only 5. The atlas also includes the part of Fermat's Last Theorem formalized so far and a Lean proof about the Navier–Stokes equations of fluid flow, which critics say does not settle the million-dollar prize problem about those equations. For these last two, steps were assigned to fields more roughly, from file names alone.

To explore, choose a proof from the menu above the map. The Lines and Moving dot buttons switch between two views: lines showing where the proof crosses from one field to another, or a dot that walks through it step by step. The bar charts under the map compare the five proofs; clicking a bar also selects that proof.

{{< proof-atlas summary="*Fields covered* is the effective number of fields a proof’s steps are spread over: 1 if every step lies in one field, N if the steps are spread evenly over N fields, and fewer than N if they are spread unevenly. *Dependencies across fields* is the share of links between steps (one step using another) that join two different fields. For Fermat’s Last Theorem and Navier–Stokes, steps were assigned to fields more roughly than for the other three, from the names of the Lean files they sit in." >}}Where a proof goes. Each circle is a field of mathematics, placed near the fields it shares the most citations with (among about 30,000 papers). Pick a proof to see its formal version, written in the proof language Lean, drawn as lines between the fields its steps belong to. Or switch to the moving dot, which walks through the proof one step at a time.{{< /proof-atlas >}}

This atlas accompanies the essay [*The Convex Hull of Knowledge*]({{< ref "posts/2026-11-28-the-convex-hull-of-knowledge.md" >}}), on what AI reveals about the difference between mathematics and biology.
