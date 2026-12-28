# Storyboard and prompt writing

Use this reference for story-to-shot planning, turning shot briefs into prompts, or editing an existing prompt on request. It adapts the supplied SEALCaM shot-writing structure to ShotRoute; it does not require raw video analysis or issue a generation request.

## From story to shot

1. Identify the intended runtime, aspect ratio, style, sound/dialogue plan, and continuity constraints. Use the story and already supplied material; state material assumptions. Protect story causality and important reactions. If shortening a long script, identify the excerpt or compression and what it omits instead of implying that every line fits.
2. Split at meaningful changes in action, attention, or time. Give each shot one primary visible action or camera intent. Lock recurring subject appearance, wardrobe, important props and their changing states, spatial direction, lighting, and audio bridges. Preserve meaningful pauses and reactions.
3. Draft an ordered edit timeline. Use `S01`, `S02`, … for new shots and contiguous times from `00:00.000`; preserve user-supplied IDs and timing when routing or filling existing shots. Distinguish editing duration from an eligible model generation duration; if a longer clip must be generated and trimmed, route and price the generated seconds.
4. Write the prompt text for each shot, then assess the risk of that exact planned prompt. If the recommended workflow calls for a simpler variant, label it separately and do not silently replace the version the user saw.
5. Present a story plan as a three-column table: shot ID and edit time; the exact copyable generation prompt; and the risk level with the concrete source of difficulty.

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

## Plan cuts and picture references

Decide the edit first: does this shot need to open on the **same image** as the previous shot's actual cut point? Continuous screen action alone does not mean it needs the same opening image. After the three-column table, list shots with a continuity dependency or picture reference. Use `Shot ID | transition | image role | source | retain/change` as a compact handoff, not as a fourth table column.

| Transition | Image role | Planning rule |
| --- | --- | --- |
| Continue from the same image | `first_frame` | Use a clean frame at the actual edit-out point of the selected previous take. Record its shot ID, take, and timecode once known. If the take or edit-out is pending, mark the frame pending; do not assume the last frame of the generated clip is the edit-out frame. Describe the motion direction and pace that continue from that state. |
| Cut to a different angle or shot size in the same scene | `reference_image` when available; do not lock the previous image as `first_frame` | Prefer a clean reusable scene, character, wardrobe, or prop reference, or use a clear frame from the previous take for specific state. Say what to retain (layout, light direction, hand/prop state, eyeline or screen direction) and what changes (camera position, angle, shot size, opening composition). This also applies to a cut on the same action. |
| Change time or location | `reference_image` for recurring elements, otherwise `none` | Do not use the previous image to lock the first frame. Reuse only relevant character or prop references; use a new location or lighting reference if available. |

Assign reusable asset IDs such as `CHAR-01`, `SCENE-01`, and `PROP-01` once per project. Attach only relevant assets. Mark missing references as pending and describe the visual requirements in words; do not claim an image was created, extracted, or attached unless it was. A shot that needs a pending edit-out frame waits for the selected take; a shot using only available shared references can be generated independently. Label images used only to write the prompt as **writing only**, not provider input.

Example (alternative transitions for the same follow-on shot):

- `S03 | continue on the same image | first_frame | S02 selected take, edit-out timecode pending | continue the same downward handle movement`.
- `S03 | cut from medium shot to insert | reference_image | SCENE-01, PROP-01 | retain the same door, warm light from frame left, and right hand on the lever; open in a tight side-on close-up`.

The second prompt can read: `门把手侧面特写。黄铜把手装在深绿木门上，暖光从画面左侧照入。开镜时右手已握住把手，延续上一镜动作向下压；镜头固定，始终保持特写。画面不出现字幕或文字。` Keep file paths, timecodes, and attachment instructions outside the prompt. Only add provider image-number references to the handoff prompt once the actual attachment order is known.

## Compile one prompt per shot

Write one self-contained generation prompt per shot in the requested language. Use the checklist to combine the relevant details into a clear description of the shot. For story-planning output, place that prompt in the `可直接复制的提示词` column of the three-column shot table. Include spoken dialogue and relevant generated sound by default. Keep subtitles, captions, and on-screen text out of the generated picture; tell the model this in the prompt.

| Element | What the generation prompt should convey |
| --- | --- |
| Subject and continuity | Who or what is visible, where they are, and any defining appearance, wardrobe, prop state, or position that must carry across shots. A static object or environment can be the subject; do not invent a person. |
| Setting and composition | Place, time or atmosphere, the opening arrangement in the frame, and meaningful foreground/background details. |
| Visible action and timing | The primary visible action, starting state, how it unfolds, and the subject or object’s resulting state. Use relative beats when timing matters. For a static shot, state what stays still and only describe changes actually intended. |
| Camera and framing | Shot size, angle or viewpoint, focus when important, and whether the camera holds or moves. For a move, specify the direction, pace, and where it lands when relevant. Keep camera motion distinct from subject motion. |
| Lighting and visual treatment | Describe the light direction or visible source, its character or color, what it reveals or leaves in shadow, and any changes that affect the shot. State the relevant image style, color, or texture rather than relying on a generic label. |
| Audio | Include the spoken line, speaker, delivery, language, and relevant ambience or action sound when the shot uses generated audio. Keep post-production-only audio outside the copyable prompt. |
| Closing image | What the final frame shows, where the viewer’s attention lands, and what holds before the cut. Describe a cut or transition inside the prompt only when the model is meant to generate it. |

For story-planning prompts, include dialogue and relevant sound in the requested language by default. Keep subtitles, captions, and on-screen text out of the image. Honor an explicit silent-generation request or other user-stated audio choice. Translate the shot’s narrative job into visible choices: for example, reveal a prop only when the viewer is meant to notice it. Keep the editorial explanation of that job, crop instructions, cost, and post-only audio outside the prompt. Repeat essential visual anchors so the shot works alone and put separate provider controls beside the prompt. Preserve finished prompts verbatim when the user only wants a recommendation.

Example for one shot in a larger plan:

**S01 · 剪辑 4 秒 / 生成 5 秒 · 16:9 · 720P · 无声**

```text
傍晚的街边公交站。摄影机贴着湿路沿，略向下俯拍一滩浅水，锁定机位。画面左下有一小段粗糙的深灰沥青，积水从近处延伸到画面中央；一盏暖黄站灯只以倒影出现，雨棚的金属立柱在右上角虚成一道暗灰色竖线。焦点留在水面，不拉到背景。天光偏冷，灯影柔和，亮部不要过曝。

开镜时，水里的椭圆灯影还能看出完整边缘。第一滴雨落在倒影左侧，散开的圆纹把灯影推成细碎的暖黄横线；随后两处新的涟漪一前一后相撞，近处的碎光短暂暗下去，又随着水面重新接拢。摄影机始终不推、不摇，变化只来自雨滴和倒影。

结尾保持原构图，等画面中央最后一圈涟漪向路沿扩散，灯影还没完全恢复就切走。写实质感，冷灰蓝为主，只保留积水上这一处暖色。不出人物，不生成文字或声音。
```

剪辑备注：取前 4 秒；雨声在后期加入。备注不进入提示词。

Before delivery, verify shot IDs, edit and generation durations, continuity, camera and subject motion, and audio intended for generation. Check that every cut specifies its new composition, every first-frame dependency names its source, and pending references are distinguished from available ones. Present story plans in exactly three columns: `镜头`, `可直接复制的提示词`, and `风险难度`. In each risk cell, write `低｜…`, `中｜…`, or `高｜…` and name the actual motion, interaction, continuity, or detail that drives the level. Assess risk from the shot requirements; do not select a level without a reason. Check that every row contains the complete prompt, spoken dialogue when applicable, and the no-subtitle/no-on-screen-text direction.
