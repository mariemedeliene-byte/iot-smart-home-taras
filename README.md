# iot-smart-home-taras

Практична робота 4 «Створення системи розумного будинку з OpenHAB» (Технології IoT та SMART-технології, група alk43, Тарас Денис Миколайович).

Система розумного будинку на openHAB 4.1.0 з MQTT-брокером Mosquitto 2.0 у Docker і Python-симулятором пристроїв. Усі дані тестові, пристрої віртуальні.

## Мета

1. Підняти openHAB 4.1.0 і Mosquitto у Docker, виконати базове налаштування (`runtime.cfg`).
2. Описати Things і Channels для MQTT-пристроїв: освітлення, термостат, датчики руху й дверей, розумна розетка.
3. Створити Items із групуванням за типами та кімнатами.
4. Написати правила автоматизації: освітлення, клімат, безпека й активність, енергоспоживання.
5. Створити інтерфейс (Sitemap) і розширити систему: димер кухні та сценарні режими «Ранок», «День», «Вечір», «Ніч».

## Запуск

З кореня репозиторію:

```
docker compose up -d
pip install -r simulator/requirements.txt
python simulator/smart_home_simulator.py
```

В іншому терміналі - перегляд повідомлень брокера:

```
mosquitto_sub -h localhost -t "smarthome/+/+" -v
```

Веб-інтерфейс openHAB: `http://localhost:8080`. Логи: `docker exec -it openhab tail -f /openhab/userdata/logs/openhab.log`. Перевірка файлу compose без запуску: `docker compose config`.

Каталоги `smarthome/userdata` і `smarthome/addons` створюються контейнером під час першого запуску й виключені через `.gitignore`.

## Структура

```
docker-compose.yml                  openHAB 4.1.0 + Mosquitto 2.0 (network_mode: host)
smarthome/
  mqtt/mosquitto.conf               конфігурація брокера (без автентифікації, лише локальна мережа)
  conf/
    services/runtime.cfg            мова, регіон, часовий пояс, Sitemap за замовчуванням, логування
    things/smarthome.things         MQTT Bridge, Things і Channels
    items/smarthome.items           групи та Items
    rules/lighting.rules            автоосвітлення, керування всім світлом, вечірній і нічний режими, димер кухні
    rules/climate.rules             керування температурою, сповіщення про аномальну температуру
    rules/security.rules            відстеження активності, режим відсутності, двері, енергоспоживання
    rules/scenes.rules              сценарні режими
    sitemaps/demo.sitemap           користувацький інтерфейс
simulator/
  smart_home_simulator.py           симулятор пристроїв (paho-mqtt)
  requirements.txt
```

## Things, Items, правила, Sitemap

**Things.** MQTT Bridge `mqtt:broker:localBroker` і пристрої на темах `smarthome/<пристрій>/...`: три лампи (вітальня, спальня, кухня) з яскравістю, димер кухні, термостат (поточна й цільова температура, обігрів), датчик руху, датчик дверей, розумна розетка (стан і споживання).

**Items.** Групи `SmartHome`, `Lights`, `Climate`, `Sensors`, `Appliances`, `LivingRoom`, `Bedroom`, `Kitchen`. Керування й стан: `LivingRoomLight`, `BedroomLight`, `KitchenLight` та відповідні `*Brightness`, `KitchenDimmerPower`, `KitchenDimmerLevel`, `CurrentTemperature`, `TargetTemperature`, `Heating`, `MotionDetector`, `DoorSensor`, `SmartSocket`, `SocketConsumption`. Службові: `AllLights`, `HomeMode`, `ComfortIndex`, `LastActivity`, `SceneMode`.

**Правила.**

| Файл | Правила |
| --- | --- |
| `lighting.rules` | автоматичне ввімкнення світла при русі (день 80 %, ніч 30 %), автовимкнення через 5 хв, керування всім освітленням, вечірній режим, нічний режим, плавне ввімкнення й вимкнення димера кухні |
| `climate.rules` | розумне керування температурою (обігрів, індекс комфорту), сповіщення про аномальну температуру |
| `security.rules` | відстеження активності, визначення режиму відсутності (`AWAY` після 2 год без активності, повернення в `HOME`), контроль дверей, моніторинг енергоспоживання (аварійне вимкнення розетки при критичному споживанні) |
| `scenes.rules` | сценарні режими «Ранок», «День», «Вечір», «Ніч» (`SceneMode`) |

**Sitemap `demo`.** Розділи: «Огляд», «Швидкі дії», «Сценарії», «Освітлення за кімнатами», «Клімат-контроль», «Датчики безпеки», «Енергоспоживання».

## Відмінності від фрагментів з методички

Під час перенесення коду виправлено місця, які не працювали б в openHAB 4.1.0 або в paho-mqtt 2.x:

- `climate.rules`: `switch` з діапазонами `case 6..8:` замінено на ланцюжок `if / else if`; додано перевірки `NULL`/`UNDEF` перед приведенням станів; `Math.max(0.0, ...)` замість змішування int і double; у режимі `AWAY` бажана температура 18 °C.
- `security.rules`: додано `import java.time.Duration`, порівняння `HomeMode` через `.toString`; у режимі `AWAY` команди освітленню не вважаються активністю (інакше режим одразу повертався в `HOME`).
- `simulator`: сумісне створення MQTT-клієнта для paho-mqtt 1.x і 2.x, обробка команд `.../brightness/set`, публікація початкового стану датчиків.
- `runtime.cfg`: ключі локалізації `org.openhab.i18n:language`, `region`, `timezone`.

## Перевірки без запуску сервісів

Виконано Python-скриптом над копією файлів без запуску openHAB, Docker і Mosquitto:

- `docker-compose.yml` розбирається як YAML, містить сервіси `openhab` і `mqtt-broker`;
- `smart_home_simulator.py` компілюється (`py_compile`);
- баланс дужок у `.things`, `.items`, `.rules`, `.sitemap`;
- кожен `channel=` в Items існує у Things і навпаки; усі Items із `.sitemap` і `.rules` оголошені в `smarthome.items`; ім'я Sitemap `demo` збігається з іменем файлу;
- логіка симулятора (виклик `handle_command` із підставним MQTT-клієнтом) дає очікувані значення.

## Тест-кейси

Очікувані результати тест-кейсів T1-T17 (сервіси під час підготовки не запускалися, фактичні результати нижче в розділі «Що ще не зроблено»):

| № | Тест-кейс | Кроки | Очікуваний результат |
| --- | --- | --- | --- |
| T1 | Доступність openHAB | Відкрити `http://localhost:8080` | Відкривається стартовий екран openHAB |
| T2 | Статус Things | Settings → Things | Усі Things (світло ×3, димер, термостат, датчики руху й дверей, розетка) зі статусом ONLINE |
| T3 | Публікація даних симулятором | `mosquitto_sub -h localhost -t "smarthome/+/+" -v` при працюючому симуляторі | Надходять повідомлення `smarthome/thermostat/current_temp` тощо кожні ~30 с |
| T4 | Керування світлом з інтерфейсу | У Sitemap увімкнути «Світло у вітальні» | В `mosquitto_sub` з’являється `smarthome/living_room_light/set ON`, потім `.../state ON`; Item стає `ON` |
| T5 | Команда через MQTT | `mosquitto_pub -h localhost -t "smarthome/living_room_light/set" -m "ON"` | Item `LivingRoomLight` отримує стан `ON` |
| T6 | Сценарій 1: автоосвітлення | `mosquitto_pub -h localhost -t "smarthome/motion_detector/state" -m "ON"` | У логах «Виявлено рух», «Денний режим освітлення» (06:00–22:00) або «Нічний режим освітлення»; світло у вітальні `ON`, яскравість 80 % (день) або 30 % (ніч) |
| T7 | Сценарій 1: автовимкнення | Після T6 чекати 5 хв без руху (датчик `OFF`) | У логах «Автоматичне вимкнення світла», `LivingRoomLight` = `OFF` |
| T8 | Сценарій 2: клімат | `mosquitto_pub -h localhost -t "smarthome/thermostat/set" -m "23.5"` або зміна `Setpoint` у Sitemap | `TargetTemperature` = 23.5 °C; при `current_temp < target − 0.5` Item `Heating` = `ON`; оновлюється `ComfortIndex` (10 − 2·|різниця|, не менше 0) |
| T9 | Аномальна температура | `mosquitto_pub -h localhost -t "smarthome/thermostat/current_temp" -m "31"` | У логах попередження «УВАГА: Дуже висока температура: 31°C» |
| T10 | Сценарій 3: режим відсутності | Не створювати активності 2+ год (для прискорення в `security.rules` тимчасово зменшити поріг 120 хв) | `HomeMode` = `AWAY`, світло вимкнено, цільова температура 18 °C, у логах «Активація режиму відсутності» |
| T11 | Повернення додому | Після T10 створити активність (датчик руху `ON`) і дочекатися запуску cron-правила | `HomeMode` = `HOME`, цільова температура 21 °C, у логах «Повернення додому виявлено» |
| T12 | Контроль дверей | `mosquitto_pub -h localhost -t "smarthome/door_sensor/state" -m "OPEN"` | У логах «Двері відчинено»; у режимі `AWAY` — попередження та ввімкнення всього світла; через 5 хв при відчинених дверях — попередження «Двері відчинені більше 5 хвилин!» |
| T13 | Контроль енергоспоживання | `mosquitto_pub -h localhost -t "smarthome/smart_socket/power" -m "250"` | Лог «Критичне споживання! Вимкнення розетки»; `SmartSocket` отримує команду `OFF` |
| T14 | Керування всім освітленням | Увімкнути `AllLights` | Три лампи `ON`, яскравість 70 %; у логах «Команда для всього освітлення: ON» |
| T15 | Димер кухні | Увімкнути «Димер кухні» | Рівень зростає кроками 20 → 80 %; у логах «Димер кухні: плавне ввімкнення» і «досягнуто рівня 80 %» |
| T16 | Сценарні режими | У Sitemap вибрати «Ранок», «День», «Вечір», «Ніч» | Для кожного режиму виконуються дії з `scenes.rules`; у логах «Активація сценарію: <ім’я>» |
| T17 | Вечірній і нічний режими | Дочекатися 19:00 і 23:00 (або змінити cron) | О 19:00 `HomeMode` = `EVENING`, о 23:00 — `NIGHT` і світло вимкнено |

## Що ще не зроблено

- openHAB, Docker-контейнери, Mosquitto і симулятор не запускалися; `docker compose config` не виконувався (Docker на ПК студента не встановлено).
- Тест-кейси T1-T17 не виконувалися, тому фактичних результатів немає. Синтаксис DSL правил без openHAB не перевірено; вплив рядків `defaultSitemap` і `log4j2.rootLogger.level` у `runtime.cfg` також потребує підтвердження після запуску.
- Скриншотів у репозиторії немає: не зроблено головну сторінку openHAB, Settings -> Things (статус ONLINE), Settings -> Items, Sitemap `demo`, логи правил, вивід `mosquitto_sub`.
- Аналіз `openhab.log` за категоріями `Lighting`, `Climate`, `Security`, `Energy`, `Scenes` не виконано.

## Декларація використання ШІ

Відповідно до принципів академічної доброчесності зазначаю, що під час виконання роботи використовувався ШІ-асистент Claude (Anthropic) для: налагодження коду, пошуку довідкової інформації та форматування звітів і документації.

- Інструмент: Claude (Anthropic), через Claude Code.
- Мета: налагодження коду, пошук довідкової інформації, форматування звітів і документації.
- Що увійшло до роботи: виправлення й адаптація конфігураційних файлів openHAB та симулятора, текст README.
