# Storyboard and prompt writing

Use this reference for story-to-shot planning, turning shot briefs into prompts, or editing an existing prompt on request. It adapts the supplied SEALCaM shot-writing structure to ShotRoute; it does not require raw video analysis or issue a generation request.

## From story to shot

1. Identify the intended runtime, aspect ratio, style, sound/dialogue plan, and continuity constraints. Use the story and already supplied material; state material assumptions. Protect story causality and important reactions. If shortening a long script, identify the excerpt or compression and what it omits instead of implying that every line fits.
2. Split at meaningful changes in action, attention, or time. Give each shot one primary visible action or camera intent. Lock recurring subject appearance, wardrobe, important props and their changing states, spatial direction, lighting, and audio bridges. Preserve meaningful pauses and reactions.
3. Draft an ordered edit timeline. Use `S01`, `S02`, … for new shots and contiguous times from `00:00.000`; preserve user-supplied IDs and timing when routing or filling existing shots. Distinguish editing duration from an eligible model generation duration; if a longer clip must be generated and trimmed, route and price the generated seconds.
4. Define the reusable visual assets, then plan the boundary between every adjacent pair of shots before writing the prompts. Keep the shot IDs and boundaries of existing briefs unless the user asks for a recut.
5. Write each standalone prompt, then assess the risk of that exact prompt. If a simpler variant is useful, label it separately. Present the asset section, the three-column shot table, a short continuity and edit handoff when useful, then any model and cost recommendations.

## SEALCaM fields

Use the SEALCaM fields to plan and review shots. For a full production script, present all 13 fields in order beneath a localized shot heading such as `## S01｜00:00.000–00:03.000｜3.000 秒`. Use the generation prompt checklist below for the copyable prompt.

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
12. **连续性 / Continuity:** give the transition from the previous shot, picture reference role and source if any, and what persists or changes in subjects, props, positioning, eyelines, movement, light, and sound.
13. **改编约束 / Adaptation constraints:** note applicable keep/replace/adjust/remove decisions, or state that no adaptation is required. Do not invent details purportedly observed in an unavailable reference or supplied as fact.

## Prepare reusable visual assets

Before the shot table, list the visuals that need a consistent appearance across independently generated shots. Give each character, wardrobe set, location, prop, or recurring visual effect one stable ID such as `CHAR-01`, `SCENE-01`, or `PROP-01`. Omit one-off details that do not need a reference. Reuse an approved or supplied asset when it already meets the brief; write a standalone image-generation prompt for each asset still to be made. Mark planned images as pending, not generated or attached.

For each new image, specify its subject and fixed visual traits, useful viewpoint and framing, lighting, palette, materials or texture, and restrictions that affect reuse. Show the features the shots need: for example, use a full-body view if later shots depend on shoes, and a wide view if layout matters. Preserve the requested style and aspect ratio where useful, without confusing a reference image's framing with the video output ratio. Use one clear image per asset by default; keep labels and layout annotations out of the picture. If the new asset depends on another reference, state the source and what to borrow, such as a character's silhouette for a recurring shadow.

In each shot's first column, list the planned attachments in order and distinguish provider input from images used for writing only. When the provider supports numbered image references and the handoff order is known, name each image's visual job in the prompt itself, for example `图1参考门的颜色和材质，图2参考把手的形状`. Keep project asset IDs, file paths, and upload instructions outside the copyable prompt. Repeat essential visual anchors in words; do not make a shot depend on another prompt to be understood.

## Plan cuts and picture references

Design the boundary between each pair of clips as **what the outgoing clip shows when it ends → what the incoming clip shows when it starts**. Pick a handoff the viewer can read: a continuing action, gaze, screen direction, light change, object state, or deliberate contrast. Write the outgoing cue into its prompt's closing beat and the incoming cue into the next prompt's opening beat. Carry over relevant details such as which hand is holding the object, the direction of motion, and which light is still on. Continue the action from the cut point rather than replaying it. Give the first clip a clear opening and the last clip an explicit ending.

An editor's cut between clips is not an effect the model needs to render. For a hard cut, describe the two visible states in their respective prompts and put the join in the edit handoff. When the model should generate a cut **inside** one clip, give its relative time, describe the framing before and after the cut, and say which action carries through. For a continuous take, say it stays unbroken where that matters. Keep post-only dissolves, audio bridges, and edit timecodes in the handoff; avoid incidental fades or transitions in generated clips.

| Transition | Image role | Planning rule |
| --- | --- | --- |
| Independent clips in the same scene, including a cut on an action | `reference_image` when available | Reuse relevant approved assets and change the angle or shot size when it helps hide inevitable framing differences. Describe the opening state; do not require a match to the previous clip's pixels. This is the ordinary-reference workflow. |
| Change time or location | `reference_image` for recurring elements, otherwise `none` | Describe the new place or time and carry over only the intended action or visual anchor. The previous location does not become the next opening image. |
| Continue from the exact same image, when requested or required by the agreed workflow | `first_frame` | Use a clean frame from the actual edit-out of the selected take. Record the source shot, take, and edit time; mark the frame pending if that take or edit-out is not available. The file's final frame is only correct if it is also the edit-out. Describe how motion continues from that state. |

When the user supplies only ordinary references, choose independently generatable joins rather than planning locked first or last frames. A continuous action alone does not require the exact-image mode. Mark assets to be made and any explicitly required extract as pending; never describe them as ready. For the compact handoff after the table, list meaningful edit and continuity dependencies separately from attachment order and provider roles. Do not add a fourth shot-table column.

Example: the same door action split into independently generated clips using `SCENE-01` (dark green door) and `PROP-01` (brass lever):

- **S02 prompt ending, medium shot:** `暖光从左侧照在深绿木门上。人物右手已握住黄铜把手，手腕刚开始往下压时结束；门仍关着。`
- **S03 prompt opening and ending, side-on insert:** `黄铜把手侧面固定特写，装在深绿木门上，暖光从左侧照入。开镜时右手已经握住把手，把手微微下压；右手继续向下压到底，门缝打开一指宽。结尾保持门缝和按住把手的右手，不淡出。`
- **Edit handoff:** hard cut from medium shot to insert during the press. The clips share the hand, direction, light, and door state; no extracted frame is needed.

## Compile one prompt per shot

Write one self-contained generation prompt per shot in the requested language. Use the checklist to combine the relevant details into a clear description of the shot. For story-planning output, place that prompt in the `可直接复制的提示词` column of the three-column shot table. Include spoken dialogue and relevant generated sound by default. Keep subtitles, captions, and on-screen text out of the generated picture; tell the model this in the prompt.

| Element | What the generation prompt should convey |
| --- | --- |
| Subject and continuity | Who or what is visible, where they are, and any defining appearance, wardrobe, prop state, or position that must carry across shots. A static object or environment can be the subject; do not invent a person. |
| Setting and composition | Place, time or atmosphere, the opening arrangement in the frame, and meaningful foreground/background details. |
| Opening and edit-in | What is already true in the opening composition, including the pose, action progress, or visual cue inherited from the preceding clip when relevant. |
| Visible action and timing | The primary visible action, starting state, how it unfolds, and the subject or object’s resulting state. Use relative beats when timing matters. For a static shot, state what stays still and only describe changes actually intended. |
| Camera and framing | Shot size, angle or viewpoint, focus when important, and whether the camera holds or moves. For a move, specify the direction, pace, and where it lands when relevant. Keep camera motion distinct from subject motion. |
| Lighting and visual treatment | Describe the light direction or visible source, its character or color, what it reveals or leaves in shadow, and any changes that affect the shot. State the relevant image style, color, or texture rather than relying on a generic label. |
| Audio | Include the spoken line, speaker, delivery, language, and relevant ambience or action sound when the shot uses generated audio. Keep post-production-only audio outside the copyable prompt. |
| In-clip cuts and closing image | If the model should cut within the clip, give the relative time and both compositions. Describe what is visible at the end, whether it holds or cuts on movement, and the state the next prompt must pick up. For the final clip, state where the picture ends. |

For story-planning prompts, include dialogue and relevant sound in the requested language by default. Keep subtitles, captions, and on-screen text out of the image. Honor an explicit silent-generation request or other user-stated audio choice. Translate the shot’s narrative job into visible choices: for example, reveal a prop only when the viewer is meant to notice it. Keep the editorial explanation of that job, crop instructions, cost, and post-only audio outside the prompt. Repeat essential visual anchors so the shot works alone and put separate provider controls beside the prompt. Preserve finished prompts verbatim when the user only wants a recommendation.

Example for one shot in a larger plan:

**S01 · 剪辑 4 秒 / 生成 5 秒 · 16:9 · 720P · 无声**

```text
傍晚的街边公交站。摄影机贴着湿路沿，略向下俯拍一滩浅水，锁定机位。画面左下有一小段粗糙的深灰沥青，积水从近处延伸到画面中央；一盏暖黄站灯只以倒影出现，雨棚的金属立柱在右上角虚成一道暗灰色竖线。焦点留在水面，不拉到背景。天光偏冷，灯影柔和，亮部不要过曝。

开镜时，水里的椭圆灯影还能看出完整边缘。第一滴雨落在倒影左侧，散开的圆纹把灯影推成细碎的暖黄横线；随后两处新的涟漪一前一后相撞，近处的碎光短暂暗下去，又随着水面重新接拢。摄影机始终不推、不摇，变化只来自雨滴和倒影。

结尾保持原构图，等画面中央最后一圈涟漪向路沿扩散，最后让灯影停在还没完全恢复的状态。写实质感，冷灰蓝为主，只保留积水上这一处暖色。不出人物，不生成文字或声音。
```

剪辑备注：取前 4 秒；雨声在后期加入。备注不进入提示词。

Before delivery, verify shot IDs, edit and generation durations, attachment order and roles, camera and subject motion, and generated audio. Check that each missing reusable asset has a standalone image prompt and each referenced asset exists in the list or was supplied. Read every pair's outgoing and incoming beats together: the action should advance, essential state should match, and each visual reset should be intentional. Check that in-clip cuts have relative beats, ordinary-reference joins have no exact-frame dependency, and any requested first-frame dependency names its source and readiness. Present exactly three shot-table columns: `镜头`, `可直接复制的提示词`, and `风险难度`. Include each shot once; write `低｜…`, `中｜…`, or `高｜…` with the concrete cause. Each row must contain the complete prompt, including dialogue if applicable and the no-subtitle/no-on-screen-text instruction.
