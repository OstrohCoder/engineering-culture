# Пайплайн

## Дефект 1. Пайплайн не запускався на pull request

Що було не так. У `ci.yml` у розділі `on` був тільки `push` у `main`, тому на pull request жоден job пайплайна не запускався і перевіряти зміни до злиття було нічим.

Як побачив. Після відкриття PR #19 у його перевірках з'явилися лише «Перевірка курсу» і «Мутанти курсу», а job `lint`, `test`, `build` не було. Перший прогін CI на цьому PR (CI#23, https://github.com/OstrohCoder/engineering-culture/actions/runs/49388374834) з'явився тільки після того, як я додав `pull_request`.

Як полагодив. Додав `pull_request` з гілкою `main` у розділ `on`, коміт 0990c01.

## Дефект 2. Job lint не мав кроку checkout

Що було не так. У job `lint` не було кроку `actions/checkout`, тому runner не мав ні коду, ні `Makefile`, і `make lint` не мав що виконувати.

Як побачив. У прогоні CI#23 (https://github.com/OstrohCoder/engineering-culture/actions/runs/49388374834) job `lint` упав на кроці «Поставити Python» з повідомленням: «No file in /home/runner/work/engineering-culture/engineering-culture matched to [**/requirements.txt or **/pyproject.toml] for pip. Make sure you have checked out the target repository, or consider removing the cache step if there are no dependencies to cache.» Job впав, не дійшовши до `make lint`: кеш pip шукав `pyproject.toml` у порожній теці.

Як полагодив. Додав крок `actions/checkout@v7` першим у job `lint`, коміт a1765a8. Наступний прогін (CI#24) зелений.

## Дефект 3. Тести могли падати, а job test лишався зеленим

Що було не так. У кроці «Тести» job `test` стояв `continue-on-error: true`: падіння `make test` не ставало падінням job, тому зелений колір нічого не гарантував.

Як побачив. Я навмисно змінив очікуваний код відповіді в `test_empty_title_returns_422` (коміт b581741) і запушив. У прогоні CI#25 (https://github.com/OstrohCoder/engineering-culture/actions/runs/49389763362) job `build`, який теж ганяє тести, став червоним, а job `test` лишився зеленим, хоча тест падав.

Як полагодив. Видалив `continue-on-error: true`, коміт 89f6c3b. У прогоні на цьому коміті (CI#26, https://github.com/OstrohCoder/engineering-culture/actions/runs/49390420646) job `test` став червоним на тому самому зламаному тесті, а job `build` завис у стані «In progress» і не завершився. Тест повернуто в коміті e8f7082, після цього CI#27 зелений.
