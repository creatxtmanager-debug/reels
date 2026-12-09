# Набор для автопилота контента @anna.karas_ai

- avatar/cut_*.png — 2D-аватар Анны (позы base, surprise, phone, point, wave), 1254x1254, рот в точке (646,637).
- templates/avatar_news_scene.html — шаблон рилса «новость/польза» с аватаром (canvas, render(t), губы по env.json).
- templates/story_scene.html — шаблон мультика-истории из кадров (камера, эффекты, субтитры).
- templates/render.py — рендер через Playwright: `python3 render.py stills t1 t2` / `python3 render.py full` (поправить DUR, chdir, порт).
- templates/*sfx*.py, story_snd.py — синтез звуков и музыки (numpy).
- voice.json — (появится) модель и референс для клона голоса на fal.
