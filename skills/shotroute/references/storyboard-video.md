# Storyboard and prompt writing

Use this reference for story-to-shot planning, turning shot briefs into prompts, or editing an existing prompt on request. It adapts the supplied SEALCaM shot-writing structure to ShotRoute; it does not require raw video analysis or issue a generation request.

## From story to shot

1. Identify the intended runtime, aspect ratio, style, sound/dialogue plan, and continuity constraints. Use the story and already supplied material; state material assumptions. Protect story causality and important reactions. If shortening a long script, identify the excerpt or compression and what it omits instead of implying that every line fits.
2. Split at meaningful changes in action, attention, or time. Give each shot one primary visible action or camera intent. Lock recurring subject appearance, wardrobe, important props and their changing states, spatial direction, lighting, and audio bridges. Preserve meaningful pauses and reactions.
3. Draft an ordered edit timeline. Use `S01`, `S02`, … for new shots and contiguous times from `00:00.000`; preserve user-supplied IDs and timing when routing or filling existing shots. Distinguish editing duration from an eligible model generation duration; if a longer clip must be generated and trimmed, route and price the generated seconds.
4. Write the prompt text for each shot, then assess the risk of that exact planned prompt. If the recommended workflow calls for a simpler variant, label it separately and do not silently replace the version the user saw.

## SEALCaM fields

Use these 13 fields to author/check each new or revised shot. For a detailed script, output all fields in order beneath `## S01｜00:00.000–00:03.000｜3.000 秒` (localize for the user's language). For normal recommendations, return the compact route summary plus standalone prompt; the full production spec is optional unless requested.

1. **镜头文案 / Shot copy:** write the final visible scene and changes as concrete instructions, not an explanation of how to write them.
2. **时间安排 / Timing:** specify edit in/out, duration, key action/audio beats, and the cut point. Keep every beat within its shot.
3. **叙事作用 / Narrative role:** explain the one thing this shot needs to show or advance.
4. **主体 / Subject:** identify visible subjects and props with stable appearance, screen position, facing, scale, and relation to one another.
5. **环境 / Environment:** describe visible foreground, middle ground, background, surfaces, colors, negative space, weather, and spatial layout. Never rely on “same as above” inside a prompt.
6. **动作 / Action:** separate subject, object, environment, and interaction movement; give initial state → visible progression → end state where relevant. Do not put camera movement in this field.
7. **光线 / Lighting:** give source direction and quality, exposure contrast, color temperature, and important shadows/highlights or changes.
8. **镜头 / Camera:** specify framing, angle, point of view, composition, focus and depth of field, camera stability, and useful move direction/speed/start/end. Distinguish a fixed camera recording motion from a moving camera.
9. **画面风格 / Visual treatment:** specify medium, texture, color, and visible text or effects only as needed. Move precise text, interfaces, and other fragile elements to post when suitable.
10. **音频 / Audio:** check dialogue text, speaker, voice, delivery, rate, emotion, music, sound effects, and sync points. Identify language and time windows for on-camera lines; distinguish generated sound, silent generation, and post-production sound. Do not add speech or music to a silent shot.
11. **转场 / Transition:** state how the shot begins, ends, and connects to the next; note the terminal state for the last shot.
12. **连续性 / Continuity:** state what persists and what changes in subjects, props, positioning, eyelines, movement, light, and sound.
13. **改编约束 / Adaptation constraints:** note applicable keep/replace/adjust/remove decisions, or state that no adaptation is required. Do not invent details purportedly observed in an unavailable reference or supplied as fact.

## Compile one prompt per shot

Write a standalone paragraph or a short structured block in the requested language. Include the visible subject and environment, action over time and end state, camera/framing, lighting/style, and only the audio and exclusions the model should generate or honor. Repeat necessary visual anchors across shots. Place output parameters next to the prompt where the provider has a separate control. Do not paste narrative purpose, crop/edit instructions, cost, post-only dialogue, or the entire production worksheet into a generation prompt. If the shot is intentionally silent, label it both in generation settings and any relevant prompt instructions.

Example for one shot in a larger plan:

**S01 · 剪辑 4 秒 / 生成 5 秒 · 16:9 · 720P · 无声**

```text
傍晚的街边公交站，贴地固定特写。浅积水映出一盏偏暖的路灯，湿路沿和虚焦的金属立柱贴着画面边缘。细雨持续落水，倒影从近处一圈圈散开；最后一圈涟漪还在扩散时结束。写实、冷灰蓝雨幕，低对比度。不出人物，不推镜，不生成文字或声音。
```

剪辑备注：取前 4 秒；雨声在后期加入。备注不进入提示词。

Before delivery, check shot IDs, edit and generation durations, continuity state, camera/action separation, and which audio is actually meant for the model. Every recommended shot needs a copy-ready prompt, even when the recommended route is “no eligible model found”. Deliver all shot blocks in one chat reply unless the user requests an export. For a long plan, keep the overview and notes concise without dropping shot IDs, timing, or copy-ready prompts.
