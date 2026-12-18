# Presenting architecture

## Two different artifacts
- **Presentation** (you are in the room): slides support what you say. Keep text minimal; the story is in your voice. If the slides make sense without you, you're reading them aloud and the audience reads ahead.
- **Infodeck** (people read it alone, e.g. sent before a meeting): complete sentences, more text, each slide understandable on its own. Don't present an infodeck live, and don't send presentation slides as documentation.

## Build diagrams up incrementally
Don't show the full architecture at once; the audience reads all of it while you talk about one part. Reveal it piece by piece: start with the context, add containers one by one, then highlight the flow you're discussing. Drawing tools with layers (or one Mermaid diagram per step) make this easy.

## Control attention
- Transitions between slides signal a change of topic; animations inside a slide reveal steps. Use both deliberately and sparingly.
- A blank slide makes people look at you when the point is in what you say, not on the screen.
- One idea per slide; if a diagram needs a long explanation, it may need splitting.

## Structure that works for architecture talks
1. The problem and the drivers (characteristics, constraints) in business language.
2. The options considered and the trade-offs.
3. The decision, shown with the minimal diagram that explains it.
4. What it costs and what risk remains.
5. What you need from the audience (approval, feedback, a date).
