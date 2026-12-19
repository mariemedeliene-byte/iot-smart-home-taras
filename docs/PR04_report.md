<div class="title-page">
  <div class="title-header">
    ФАХОВИЙ КОЛЕДЖ ЗАКЛАДУ ВИЩОЇ ОСВІТИ<br>
    «МІЖНАРОДНИЙ НАУКОВО-ТЕХНІЧНИЙ УНІВЕРСИТЕТ ІМЕНІ АКАДЕМІКА ЮРІЯ БУГАЯ»
  </div>
  <div class="title-subcommittee">
    Циклова комісія інженерії програмного забезпечення та фізико-математичних дисциплін
  </div>
  <div class="title-discipline">Технології IoT та SMART-технології</div>
  <div class="title-work-type">Практична робота № 4</div>
  <div class="title-theme">на тему: «Створення системи розумного будинку з OpenHAB»</div>
  <div class="title-student-block">
    Студент групи alk43<br>
    Тарас Денис Миколайович
  </div>
  <div class="title-city-year">Київ-2026</div>
</div>


# Практична робота № 4. Створення системи розумного будинку з OpenHAB

## 1. Мета роботи та завдання

**Мета:** навчитися створювати систему домашньої автоматизації на базі openHAB, інтегрувати різні типи розумних пристроїв і розробити інтелектуальні сценарії автоматизації.

**Завдання:**

1. Встановити openHAB (за завданням — 4.1.0 у Docker; фактично використано openHAB 5.2.5 без Docker, див. розділ 6.2), виконати базове налаштування (`runtime.cfg`).
2. Підготувати MQTT-брокер (Mosquitto) і Python-симулятор розумних пристроїв.
3. Описати Things і Channels для MQTT-пристроїв (освітлення, термостат, датчики руху та дверей, розумна розетка).
4. Створити Items із групуванням за типами та кімнатами.
5. Розробити правила автоматизації (освітлення, клімат, безпека й активність, енергоспоживання).
6. Створити користувацький інтерфейс (Sitemap).
7. Протестувати систему та проаналізувати логи.
8. Розширити функціональність: розумний димер кухні та сценарні режими «Ранок», «День», «Вечір», «Ніч».

## 2. Теоретичні відомості

OpenHAB (Open Home Automation Bus) — відкрита платформа домашньої автоматизації, що інтегрує пристрої різних виробників, дає змогу створювати складні сценарії, забезпечує єдиний інтерфейс керування та зберігання історії даних.

Основні поняття openHAB:

| Компонент | Призначення |
| :--- | :--- |
| Things | фізичні пристрої або віртуальні сервіси (тут — MQTT-пристрої за темами брокера) |
| Channels | канали зв’язку Thing з Items; для MQTT кожен канал зіставлено з темою стану та/або команди |
| Items | логічна абстракція стану пристрою (Switch, Dimmer, Number, Contact, String, DateTime, Group) |
| Rules | правила автоматизації за схемою «тригер — дія» (зміна Item, команда, cron-розклад) |
| Sitemaps | користувацькі інтерфейси для відображення й керування Items |

Взаємодія в роботі відбувається через MQTT: симулятор публікує стани пристроїв у теми `smarthome/<пристрій>/...`, openHAB підписується на них через MQTT Binding і надсилає команди в теми `.../set`.

## 3. Хід виконання

1. Підготовлено `docker-compose.yml` з двома сервісами: openHAB 4.1.0 і Mosquitto 2.0 (еквівалент команд `docker run` із завдань 1.1 та 2.1).
2. Створено структуру `smarthome/conf/{things,items,rules,sitemaps,services}` і файл `runtime.cfg`.
3. Підготовлено Python-симулятор `smart_home_simulator.py`.
4. Описано Things (`smarthome.things`), Items (`smarthome.items`), правила (`lighting.rules`, `climate.rules`, `security.rules`, `scenes.rules`) та Sitemap (`demo.sitemap`).
5. Виконано перевірку файлів без запуску сервісів (розділ 6.1).
6. Запущено openHAB 5.2.5 (розпакований дистрибутив Windows, **без Docker**), Mosquitto і симулятор на ПК студента, виконано тест-кейси T1–T17 і створено скриншоти — див. розділи 5 і 6. Файл `docker-compose.yml` (openHAB 4.1.0) підготовлено, але в Docker не запускався.

Команди запуску за `docker-compose.yml` (із кореня репозиторію `iot-smart-home-taras`; у цьому прогоні замість Docker використано openHAB 5.2.5 без контейнерів, див. розділ 6.2):

```bash
docker compose up -d
pip install -r simulator/requirements.txt
python simulator/smart_home_simulator.py
# в іншому терміналі
mosquitto_sub -h localhost -t "smarthome/+/+" -v
```

Веб-інтерфейс: `http://localhost:8080`. Перегляд логів: `docker exec -it openhab tail -f /openhab/userdata/logs/openhab.log`.

## 4. Код конфігурації

Нижче наведено повний код усіх файлів конфігурації (джерело — репозиторій `iot-smart-home-taras`; ті самі файли лежать у каталогах `docker-compose.yml`, `smarthome/` і `simulator/`).

### 4.1. docker-compose.yml

```yaml
# Практична робота 4. Система розумного будинку з openHAB.
# Еквівалент команд docker run з завдання 1.1 та 2.1 (openHAB 4.1.0 + Mosquitto 2.0).
# Запуск:  docker compose up -d      Перевірка файлу:  docker compose config
services:
  openhab:
    image: openhab/openhab:4.1.0
    container_name: openhab
    restart: unless-stopped
    network_mode: host            # як у завданні (--net=host); веб-інтерфейс: http://localhost:8080
    environment:
      JAVA_OPTS: "-Duser.timezone=Europe/Kiev"
    volumes:
      - ./smarthome/conf:/openhab/conf
      - ./smarthome/userdata:/openhab/userdata
      - ./smarthome/addons:/openhab/addons
    depends_on:
      - mqtt-broker

  mqtt-broker:
    image: eclipse-mosquitto:2.0
    container_name: mqtt-broker
    restart: unless-stopped
    network_mode: host            # брокер доступний на localhost:1883
    volumes:
      - ./smarthome/mqtt:/mosquitto/config
```

### 4.2. mosquitto.conf

```conf
# Конфігурація Mosquitto 2.0 для навчальної роботи (без автентифікації, лише локальна мережа).
# Без файлу конфігурації Mosquitto 2.0 приймає з'єднання тільки з localhost,
# тому слухач оголошено явно.
listener 1883
allow_anonymous true
persistence false
log_dest stdout
```

### 4.3. runtime.cfg

```properties
# Регіональні налаштування
org.openhab.i18n:language=uk
org.openhab.i18n:region=UA
org.openhab.i18n:timezone=Europe/Kiev

# Основний Sitemap
org.openhab.core:defaultSitemap=demo

# Логування
org.ops4j.pax.logging.cfg:log4j2.rootLogger.level=INFO
```

### 4.4. Things (smarthome.things)

```java
// MQTT Broker Bridge
Bridge mqtt:broker:localBroker "Local MQTT Broker" [
    host="localhost",
    port=1883,
    secure=false,
    clientID="openhabmqtt"
] {

    // Освітлення
    Thing topic living_room_light "Світло у вітальні" @ "Вітальня" {
        Channels:
            Type switch : power "Увімк/Вимк" [
                stateTopic="smarthome/living_room_light/state",
                commandTopic="smarthome/living_room_light/set"
            ]
            Type dimmer : brightness "Яскравість" [
                stateTopic="smarthome/living_room_light/brightness",
                commandTopic="smarthome/living_room_light/brightness/set"
            ]
    }

    Thing topic bedroom_light "Світло у спальні" @ "Спальня" {
        Channels:
            Type switch : power "Увімк/Вимк" [
                stateTopic="smarthome/bedroom_light/state",
                commandTopic="smarthome/bedroom_light/set"
            ]
            Type dimmer : brightness "Яскравість" [
                stateTopic="smarthome/bedroom_light/brightness",
                commandTopic="smarthome/bedroom_light/brightness/set"
            ]
    }

    Thing topic kitchen_light "Світло на кухні" @ "Кухня" {
        Channels:
            Type switch : power "Увімк/Вимк" [
                stateTopic="smarthome/kitchen_light/state",
                commandTopic="smarthome/kitchen_light/set"
            ]
            Type dimmer : brightness "Яскравість" [
                stateTopic="smarthome/kitchen_light/brightness",
                commandTopic="smarthome/kitchen_light/brightness/set"
            ]
    }

    // Розумний димер кухні (завдання 8.1)
    Thing topic kitchen_dimmer "Розумний димер кухні" @ "Кухня" {
        Channels:
            Type switch : power "Увімк/Вимк" [
                stateTopic="smarthome/kitchen_dimmer/state",
                commandTopic="smarthome/kitchen_dimmer/set"
            ]
            Type dimmer : level "Рівень" [
                stateTopic="smarthome/kitchen_dimmer/level",
                commandTopic="smarthome/kitchen_dimmer/level/set"
            ]
    }

    // Термостат
    Thing topic thermostat "Термостат" @ "Вітальня" {
        Channels:
            Type number : current_temp "Поточна температура" [
                stateTopic="smarthome/thermostat/current_temp"
            ]
            Type number : target_temp "Цільова температура" [
                stateTopic="smarthome/thermostat/target_temp",
                commandTopic="smarthome/thermostat/set"
            ]
            Type switch : heating "Обігрів" [
                stateTopic="smarthome/thermostat/heating"
            ]
    }

    // Датчики
    Thing topic motion_sensor "Датчик руху" @ "Коридор" {
        Channels:
            Type switch : motion "Рух виявлено" [
                stateTopic="smarthome/motion_detector/state"
            ]
    }

    Thing topic door_sensor "Датчик дверей" @ "Вхід" {
        Channels:
            Type contact : state "Стан дверей" [
                stateTopic="smarthome/door_sensor/state"
            ]
    }

    // Розумна розетка
    Thing topic smart_socket "Розумна розетка" @ "Кухня" {
        Channels:
            Type switch : power "Увімк/Вимк" [
                stateTopic="smarthome/smart_socket/state",
                commandTopic="smarthome/smart_socket/set"
            ]
            Type number : consumption "Споживання" [
                stateTopic="smarthome/smart_socket/power"
            ]
    }
}
```

### 4.5. Items (smarthome.items)

```java
// Основні групи
Group SmartHome "Розумний будинок" <house>
Group Lights "Освітлення" <lightbulb> (SmartHome)
Group Climate "Клімат" <heating> (SmartHome)
Group Sensors "Датчики" <sensor> (SmartHome)
Group Appliances "Прилади" <socket> (SmartHome)

// Кімнати
Group LivingRoom "Вітальня" <sofa> (SmartHome)
Group Bedroom "Спальня" <bedroom> (SmartHome)
Group Kitchen "Кухня" <kitchen> (SmartHome)

// Освітлення
Switch LivingRoomLight "Світло у вітальні [%s]" <lightbulb> (Lights, LivingRoom) {
    channel="mqtt:topic:localBroker:living_room_light:power"
}
Dimmer LivingRoomBrightness "Яскравість вітальні [%d %%]" <slider> (Lights, LivingRoom) {
    channel="mqtt:topic:localBroker:living_room_light:brightness"
}
Switch BedroomLight "Світло у спальні [%s]" <lightbulb> (Lights, Bedroom) {
    channel="mqtt:topic:localBroker:bedroom_light:power"
}
Dimmer BedroomBrightness "Яскравість спальні [%d %%]" <slider> (Lights, Bedroom) {
    channel="mqtt:topic:localBroker:bedroom_light:brightness"
}
Switch KitchenLight "Світло на кухні [%s]" <lightbulb> (Lights, Kitchen) {
    channel="mqtt:topic:localBroker:kitchen_light:power"
}
Dimmer KitchenBrightness "Яскравість кухні [%d %%]" <slider> (Lights, Kitchen) {
    channel="mqtt:topic:localBroker:kitchen_light:brightness"
}

// Розумний димер кухні (завдання 8.1)
Switch KitchenDimmerPower "Димер кухні [%s]" <lightbulb> (Lights, Kitchen) {
    channel="mqtt:topic:localBroker:kitchen_dimmer:power"
}
Dimmer KitchenDimmerLevel "Рівень димера кухні [%d %%]" <slider> (Lights, Kitchen) {
    channel="mqtt:topic:localBroker:kitchen_dimmer:level"
}

// Клімат
Number CurrentTemperature "Поточна температура [%.1f °C]" <temperature> (Climate, LivingRoom) {
    channel="mqtt:topic:localBroker:thermostat:current_temp"
}
Number TargetTemperature "Цільова температура [%.1f °C]" <temperature> (Climate, LivingRoom) {
    channel="mqtt:topic:localBroker:thermostat:target_temp"
}
Switch Heating "Обігрів [%s]" <fire> (Climate, LivingRoom) {
    channel="mqtt:topic:localBroker:thermostat:heating"
}

// Датчики
Switch MotionDetector "Датчик руху [%s]" <motion> (Sensors) {
    channel="mqtt:topic:localBroker:motion_sensor:motion"
}
Contact DoorSensor "Датчик дверей [%s]" <door> (Sensors) {
    channel="mqtt:topic:localBroker:door_sensor:state"
}

// Прилади
Switch SmartSocket "Розумна розетка [%s]" <socket> (Appliances, Kitchen) {
    channel="mqtt:topic:localBroker:smart_socket:power"
}
Number SocketConsumption "Споживання розетки [%.0f Вт]" <energy> (Appliances, Kitchen) {
    channel="mqtt:topic:localBroker:smart_socket:consumption"
}

// Віртуальні Items для автоматизації
Switch AllLights "Все освітлення [%s]" <lightbulb> (SmartHome)
String HomeMode "Режим будинку [%s]" <house> (SmartHome)
Number ComfortIndex "Індекс комфорту [%.1f]" <line> (SmartHome)
DateTime LastActivity "Остання активність [%1$td.%1$tm.%1$tY %1$tH:%1$tM]" <clock> (SmartHome)

// Сценарні режими (завдання 8.2)
String SceneMode "Сценарій [%s]" <scene> (SmartHome)
```

### 4.6. Rules: lighting.rules

```java
rule "Автоматичне включення світла при русі"
when
    Item MotionDetector changed to ON
then
    logInfo("Lighting", "Виявлено рух - включення світла")

    // Перевірка часу доби
    var hour = now.getHour()

    if (hour >= 6 && hour < 22) {
        // Денний режим - яскраве світло
        LivingRoomLight.sendCommand(ON)
        LivingRoomBrightness.sendCommand(80)
        logInfo("Lighting", "Денний режим освітлення")
    } else {
        // Нічний режим - приглушене світло
        LivingRoomLight.sendCommand(ON)
        LivingRoomBrightness.sendCommand(30)
        logInfo("Lighting", "Нічний режим освітлення")
    }

    // Автоматичне вимкнення через 5 хвилин
    createTimer(now.plusMinutes(5), [|
        if (MotionDetector.state == OFF) {
            LivingRoomLight.sendCommand(OFF)
            logInfo("Lighting", "Автоматичне вимкнення світла")
        }
    ])
end

rule "Керування всім освітленням"
when
    Item AllLights received command
then
    val command = receivedCommand
    logInfo("Lighting", "Команда для всього освітлення: " + command)

    LivingRoomLight.sendCommand(command)
    BedroomLight.sendCommand(command)
    KitchenLight.sendCommand(command)

    if (command == ON) {
        LivingRoomBrightness.sendCommand(70)
        BedroomBrightness.sendCommand(70)
        KitchenBrightness.sendCommand(70)
    }
end

rule "Вечірній режим освітлення"
when
    Time cron "0 0 19 * * ?" // 19:00
then
    logInfo("Lighting", "Активація вечірнього режиму")

    // Тепле приглушене освітлення
    LivingRoomLight.sendCommand(ON)
    LivingRoomBrightness.sendCommand(60)

    BedroomLight.sendCommand(ON)
    BedroomBrightness.sendCommand(40)

    HomeMode.postUpdate("EVENING")
end

rule "Нічний режим"
when
    Time cron "0 0 23 * * ?" // 23:00
then
    logInfo("Lighting", "Активація нічного режиму")

    // Вимкнення основного освітлення
    AllLights.sendCommand(OFF)
    HomeMode.postUpdate("NIGHT")
end

// Завдання 8.1: плавне регулювання розумного димера кухні
rule "Плавне ввімкнення димера кухні"
when
    Item KitchenDimmerPower received command ON
then
    logInfo("Lighting", "Димер кухні: плавне ввімкнення")

    // Підйом рівня з кроком 10 % кожні 300 мс (до 80 %)
    for (var i = 20; i <= 80; i = i + 10) {
        KitchenDimmerLevel.sendCommand(i)
        Thread::sleep(300)
    }
    logInfo("Lighting", "Димер кухні: досягнуто рівня 80 %")
end

rule "Плавне вимкнення димера кухні"
when
    Item KitchenDimmerPower received command OFF
then
    logInfo("Lighting", "Димер кухні: вимкнення")
end
```

### 4.7. Rules: climate.rules

```java
rule "Розумне керування температурою"
when
    Item CurrentTemperature received update or
    Item MotionDetector changed or
    Time cron "0 */10 * * * ?" // Кожні 10 хвилин
then
    // Дані ще не надійшли від термостата - пропускаємо виконання
    if (CurrentTemperature.state == NULL || CurrentTemperature.state == UNDEF ||
        TargetTemperature.state == NULL || TargetTemperature.state == UNDEF) {
        return;
    }

    val currentTemp = CurrentTemperature.state as DecimalType
    val targetTemp = TargetTemperature.state as DecimalType

    var recentActivity = false
    if (LastActivity.state instanceof DateTimeType) {
        recentActivity = (LastActivity.state as DateTimeType).zonedDateTime.isAfter(now.minusMinutes(30))
    }
    val isPresent = (MotionDetector.state == ON || recentActivity)

    var desiredTemp = 21.0 // Базова температура
    val hour = now.getHour()

    // Налаштування за часом доби
    if (hour >= 6 && hour <= 8) {
        desiredTemp = 22.0  // Ранок
    } else if (hour >= 9 && hour <= 17) {
        desiredTemp = 20.0  // День (економія)
    } else if (hour >= 18 && hour <= 22) {
        desiredTemp = 22.5  // Вечір (комфорт)
    } else {
        desiredTemp = 19.0  // Ніч (економія)
    }

    // Корекція за присутністю
    if (!isPresent) {
        desiredTemp = desiredTemp - 2.0
    }

    // У режимі відсутності підтримується енергоощадна температура
    if (HomeMode.state.toString == "AWAY") {
        desiredTemp = 18.0
    }

    // Застосування нової температури
    if (Math.abs(targetTemp.doubleValue - desiredTemp) > 0.5) {
        logInfo("Climate",
            String.format("Зміна температури: %.1f°C -> %.1f°C (присутність: %s)",
                targetTemp.doubleValue, desiredTemp, isPresent))
        TargetTemperature.sendCommand(desiredTemp)
    }

    // Розрахунок індексу комфорту
    val tempDiff = Math.abs(currentTemp.doubleValue - desiredTemp)
    val comfort = Math.max(0.0, 10.0 - tempDiff * 2.0)
    ComfortIndex.postUpdate(comfort)
end

rule "Сповіщення про аномальну температуру"
when
    Item CurrentTemperature received update
then
    if (CurrentTemperature.state == NULL || CurrentTemperature.state == UNDEF) {
        return;
    }
    val temp = CurrentTemperature.state as DecimalType

    if (temp.doubleValue < 15.0) {
        logWarn("Climate", "УВАГА: Дуже низька температура: " + temp + "°C")
    } else if (temp.doubleValue > 30.0) {
        logWarn("Climate", "УВАГА: Дуже висока температура: " + temp + "°C")
    }
end
```

### 4.8. Rules: security.rules

```java
import java.time.Duration

rule "Відстеження активності"
when
    Item MotionDetector changed to ON or
    Item DoorSensor changed or
    Item AllLights received command or
    Item LivingRoomLight received command or
    Item BedroomLight received command or
    Item KitchenLight received command
then
    // Автоматичні команди освітленню в режимі відсутності не вважаються активністю людини
    if (HomeMode.state.toString == "AWAY" && triggeringItemName != "MotionDetector" && triggeringItemName != "DoorSensor") {
        return;
    }
    LastActivity.postUpdate(new DateTimeType())
    logInfo("Security", "Активність зафіксована: " + triggeringItemName)
end

rule "Визначення режиму відсутності"
when
    Time cron "0 */15 * * * ?" // Кожні 15 хвилин
then
    if (!(LastActivity.state instanceof DateTimeType)) {
        return;
    }
    val lastActivity = LastActivity.state as DateTimeType
    val minutesAgo = Duration.between(lastActivity.zonedDateTime, now).toMinutes()

    if (minutesAgo > 120 && HomeMode.state.toString != "AWAY") {
        logInfo("Security", "Активація режиму відсутності (без активності " + minutesAgo + " хв)")
        HomeMode.postUpdate("AWAY")

        // Енергоощадження
        AllLights.sendCommand(OFF)
        TargetTemperature.sendCommand(18.0)

    } else if (minutesAgo < 5 && HomeMode.state.toString == "AWAY") {
        logInfo("Security", "Повернення додому виявлено")
        HomeMode.postUpdate("HOME")

        // Відновлення комфортних умов
        TargetTemperature.sendCommand(21.0)
    }
end

rule "Контроль дверей"
when
    Item DoorSensor changed to OPEN
then
    logInfo("Security", "Двері відчинено")

    if (HomeMode.state.toString == "AWAY") {
        logWarn("Security", "УВАГА: Двері відчинено в режимі відсутності!")

        // Включення всього освітлення як сигнал
        AllLights.sendCommand(ON)
        LivingRoomBrightness.sendCommand(100)
    }

    // Нагадування закрити двері через 5 хвилин
    createTimer(now.plusMinutes(5), [|
        if (DoorSensor.state == OPEN) {
            logWarn("Security", "Двері відчинені більше 5 хвилин!")
        }
    ])
end

rule "Моніторинг енергоспоживання"
when
    Item SocketConsumption received update
then
    if (SocketConsumption.state == NULL || SocketConsumption.state == UNDEF) {
        return;
    }
    val consumption = SocketConsumption.state as DecimalType

    if (consumption.doubleValue > 150) {
        logInfo("Energy", "Високе споживання розетки: " + consumption + " Вт")
    }

    // Автоматичне вимкнення при перевищенні 200 Вт
    if (consumption.doubleValue > 200) {
        logWarn("Energy", "Критичне споживання! Вимкнення розетки")
        SmartSocket.sendCommand(OFF)
    }
end
```

### 4.9. Rules: scenes.rules (завдання 8.2)

```java
rule "Сценарні режими"
when
    Item SceneMode received command
then
    val scene = receivedCommand.toString
    logInfo("Scenes", "Активація сценарію: " + scene)

    switch(scene) {
        case "MORNING": {
            // Ранковий режим
            AllLights.sendCommand(ON)
            LivingRoomBrightness.sendCommand(80)
            TargetTemperature.sendCommand(22.0)
        }
        case "DAY": {
            // Денний режим
            AllLights.sendCommand(OFF)
            TargetTemperature.sendCommand(20.0)
        }
        case "EVENING": {
            // Вечірній режим
            LivingRoomLight.sendCommand(ON)
            LivingRoomBrightness.sendCommand(60)
            TargetTemperature.sendCommand(22.5)
        }
        case "NIGHT": {
            // Нічний режим
            AllLights.sendCommand(OFF)
            TargetTemperature.sendCommand(19.0)
        }
    }
end
```

### 4.10. Sitemap (demo.sitemap)

```java
sitemap demo label="Розумний будинок - Практична робота" {

    Frame label="Огляд" icon="overview" {
        Text item=HomeMode icon="house"
        Text item=ComfortIndex icon="line"
        Text item=CurrentTemperature icon="temperature"
        Text item=LastActivity icon="clock"
    }

    Frame label="Швидкі дії" icon="settings" {
        Switch item=AllLights icon="lightbulb"
        Setpoint item=TargetTemperature icon="temperature" minValue=16 maxValue=26 step=0.5
        Switch item=SmartSocket icon="socket"
    }

    Frame label="Сценарії" icon="scene" {
        Selection item=SceneMode icon="scene" mappings=[MORNING="Ранок", DAY="День", EVENING="Вечір", NIGHT="Ніч"]
    }

    Frame label="Освітлення за кімнатами" icon="lightbulb" {
        Text label="Вітальня" icon="sofa" {
            Switch item=LivingRoomLight icon="lightbulb"
            Slider item=LivingRoomBrightness icon="slider"
        }

        Text label="Спальня" icon="bedroom" {
            Switch item=BedroomLight icon="lightbulb"
            Slider item=BedroomBrightness icon="slider"
        }

        Text label="Кухня" icon="kitchen" {
            Switch item=KitchenLight icon="lightbulb"
            Slider item=KitchenBrightness icon="slider"
            Switch item=KitchenDimmerPower icon="lightbulb"
            Slider item=KitchenDimmerLevel icon="slider"
        }
    }

    Frame label="Клімат-контроль" icon="heating" {
        Text item=CurrentTemperature icon="temperature"
        Setpoint item=TargetTemperature icon="temperature" minValue=16 maxValue=26 step=0.5
        Switch item=Heating icon="fire"
        Text item=ComfortIndex icon="line"
    }

    Frame label="Датчики безпеки" icon="shield" {
        Switch item=MotionDetector icon="motion"
        Text item=DoorSensor icon="door"
        Text item=LastActivity icon="clock"
    }

    Frame label="Енергоспоживання" icon="energy" {
        Switch item=SmartSocket icon="socket"
        Text item=SocketConsumption icon="energy"
    }
}
```

### 4.11. Симулятор пристроїв (smart_home_simulator.py)

```python
#!/usr/bin/env python3
"""
Симулятор розумних пристроїв для практичної роботи 4.

Відносно версії з завдання виправлено: сумісність з paho-mqtt 1.x та 2.x,
обробку команд яскравості (<device>/brightness/set), публікацію початкового
стану датчиків, а також додано розумний димер кухні (завдання 8.1).
"""
import random
import threading
import time

import paho.mqtt.client as mqtt

LIGHTS = ["living_room_light", "bedroom_light", "kitchen_light"]


def make_client(client_id):
    """Створює MQTT-клієнт для paho-mqtt 1.x та 2.x."""
    if hasattr(mqtt, "CallbackAPIVersion"):
        return mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id)
    return mqtt.Client(client_id)


class SmartHomeSimulator:
    def __init__(self, broker_host="localhost", broker_port=1883, client=None):
        self.client = client if client is not None else make_client("smart_home_simulator")
        self.broker_host = broker_host
        self.broker_port = broker_port
        self.running = False
        self.devices_state = {
            "living_room_light": {"power": False, "brightness": 50},
            "bedroom_light": {"power": False, "brightness": 70},
            "kitchen_light": {"power": False, "brightness": 60},
            "kitchen_dimmer": {"power": False, "level": 50},
            "thermostat": {"current_temp": 21.0, "target_temp": 22.0, "heating": False},
            "motion_detector": {"motion": False, "battery": 95},
            "door_sensor": {"open": False, "battery": 88},
            "smart_socket": {"power": False, "consumption": 0},
        }

    # --- MQTT callbacks (підпис сумісний з paho 1.x і 2.x) ---
    def on_connect(self, client, userdata, flags, rc, properties=None):
        print(f"[+] Підключено до MQTT брокера (код: {rc})")
        client.subscribe("smarthome/+/set")
        client.subscribe("smarthome/+/+/set")

    def on_message(self, client, userdata, msg):
        topic_parts = msg.topic.split("/")
        device = topic_parts[1]
        # smarthome/<device>/set -> sub = ""; smarthome/<device>/<sub>/set -> sub = <sub>
        sub = topic_parts[2] if len(topic_parts) == 4 else ""
        command = msg.payload.decode()
        print(f"[>] Команда: {device}{'/' + sub if sub else ''} -> {command}")
        self.handle_command(device, command, sub)

    def handle_command(self, device, command, sub=""):
        """Обробка команд керування пристроями"""
        if device in LIGHTS:
            state = self.devices_state[device]
            if sub == "brightness" and command.isdigit():
                state["brightness"] = max(0, min(100, int(command)))
                self.publish_device_state(device)
            elif sub == "" and command in ["ON", "OFF"]:
                state["power"] = (command == "ON")
                self.publish_device_state(device)

        elif device == "kitchen_dimmer":
            state = self.devices_state[device]
            if sub == "level" and command.isdigit():
                state["level"] = max(0, min(100, int(command)))
                self.publish_device_state(device)
            elif sub == "" and command in ["ON", "OFF"]:
                state["power"] = (command == "ON")
                self.publish_device_state(device)

        elif device == "thermostat" and sub == "" and command.replace(".", "", 1).isdigit():
            self.devices_state["thermostat"]["target_temp"] = float(command)
            self.publish_device_state("thermostat")

        elif device == "smart_socket" and sub == "" and command in ["ON", "OFF"]:
            self.devices_state[device]["power"] = (command == "ON")
            if command == "OFF":
                self.devices_state[device]["consumption"] = 0
            self.publish_device_state(device)

    def connect(self):
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        self.client.connect(self.broker_host, self.broker_port, 60)
        self.client.loop_start()
        self.running = True

    def publish_device_state(self, device):
        """Публікація стану пристрою"""
        state = self.devices_state[device]

        if device in LIGHTS:
            self.client.publish(f"smarthome/{device}/state", "ON" if state["power"] else "OFF")
            if state["power"]:
                self.client.publish(f"smarthome/{device}/brightness", state["brightness"])

        elif device == "kitchen_dimmer":
            self.client.publish("smarthome/kitchen_dimmer/state", "ON" if state["power"] else "OFF")
            self.client.publish("smarthome/kitchen_dimmer/level", state["level"])

        elif device == "thermostat":
            self.client.publish("smarthome/thermostat/current_temp", f"{state['current_temp']:.1f}")
            self.client.publish("smarthome/thermostat/target_temp", f"{state['target_temp']:.1f}")
            self.client.publish("smarthome/thermostat/heating", "ON" if state["heating"] else "OFF")

        elif device == "motion_detector":
            self.client.publish("smarthome/motion_detector/state", "ON" if state["motion"] else "OFF")

        elif device == "door_sensor":
            self.client.publish("smarthome/door_sensor/state", "OPEN" if state["open"] else "CLOSED")

        elif device == "smart_socket":
            self.client.publish("smarthome/smart_socket/state", "ON" if state["power"] else "OFF")
            if state["power"]:
                self.client.publish("smarthome/smart_socket/power", state["consumption"])

    def lighting_simulator(self):
        """Симуляція освітлення: невеликі коливання яскравості увімкнених ламп"""
        while self.running:
            for device in LIGHTS:
                if self.devices_state[device]["power"]:
                    current = self.devices_state[device]["brightness"]
                    change = random.randint(-5, 5)
                    self.devices_state[device]["brightness"] = max(10, min(100, current + change))
                    self.publish_device_state(device)
            time.sleep(60)

    def climate_simulator(self):
        """Симуляція термостату"""
        while self.running:
            thermostat = self.devices_state["thermostat"]
            current = thermostat["current_temp"]
            target = thermostat["target_temp"]

            if current < target - 0.5:
                thermostat["heating"] = True
                current += random.uniform(0.1, 0.3)
            elif current > target + 0.5:
                thermostat["heating"] = False
                current -= random.uniform(0.1, 0.2)
            else:
                current += random.uniform(-0.1, 0.1)

            thermostat["current_temp"] = current
            self.publish_device_state("thermostat")
            time.sleep(30)

    def sensors_simulator(self):
        """Симуляція датчиків"""
        while self.running:
            # Датчик руху - випадкове спрацювання (10 %)
            if random.random() < 0.1:
                self.devices_state["motion_detector"]["motion"] = True
                self.publish_device_state("motion_detector")
                print("[!] Виявлено рух!")
                threading.Timer(5.0, self.reset_motion).start()

            # Датчик дверей - рідкі зміни (5 %)
            if random.random() < 0.05:
                door = self.devices_state["door_sensor"]
                door["open"] = not door["open"]
                self.publish_device_state("door_sensor")
                print(f"[!] Двері {'відчинено' if door['open'] else 'зачинено'}")

            # Розумна розетка - імітація споживання (Вт)
            if self.devices_state["smart_socket"]["power"]:
                self.devices_state["smart_socket"]["consumption"] = random.randint(50, 200)
                self.publish_device_state("smart_socket")

            time.sleep(10)

    def reset_motion(self):
        """Скидання датчика руху"""
        self.devices_state["motion_detector"]["motion"] = False
        self.publish_device_state("motion_detector")

    def start_simulation(self):
        """Запуск симуляції"""
        print("[*] Запуск симулятора розумного будинку...")
        self.connect()

        # Публікація початкових станів
        for device in self.devices_state:
            self.publish_device_state(device)

        threading.Thread(target=self.lighting_simulator, daemon=True).start()
        threading.Thread(target=self.climate_simulator, daemon=True).start()
        threading.Thread(target=self.sensors_simulator, daemon=True).start()

        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("[*] Зупинка симуляторів...")
            self.running = False
            self.client.loop_stop()
            self.client.disconnect()


if __name__ == "__main__":
    # Встановлення залежності: pip install -r requirements.txt
    SmartHomeSimulator().start_simulation()
```

### 4.12. Відмінності від наведених у завданні фрагментів

Під час перенесення коду із завдання виправлено місця, які не працювали б у openHAB 4.1.0 або в сучасній бібліотеці paho-mqtt:

| Місце | Проблема у вихідному коді | Виправлення |
| :--- | :--- | :--- |
| `climate.rules` | `switch` із діапазонами `case 6..8:` не порівнює ціле число з діапазоном | замінено на ланцюжок `if / else if` |
| `climate.rules`, `security.rules` | приведення `state as DecimalType` / `DateTimeType` призводить до помилки, поки Item має стан `NULL` | додано перевірки `NULL`/`UNDEF` і `instanceof` |
| `climate.rules` | рядок перевірки присутності у PDF обрізаний (`...minusMinute`) | використано `now.minusMinutes(30)` |
| `climate.rules` | `Math.max(0, <double>)` змішує int і double | `Math.max(0.0, ...)` |
| `security.rules` | немає `import java.time.Duration`; `HomeMode.state != "AWAY"` порівнює State із рядком | додано імпорт, порівняння через `.toString` |
| `security.rules` | автоматичне вимкнення світла в режимі відсутності оновлювало `LastActivity` і одразу повертало режим «HOME» | у режимі «AWAY» команди освітленню активністю не вважаються |
| `climate.rules` | правило температури перебивало 18 °C режиму відсутності | у режимі «AWAY» бажана температура — 18 °C |
| симулятор | `mqtt.Client("id")` не працює в paho-mqtt 2.x | сумісне створення клієнта для 1.x і 2.x |
| симулятор | команди `.../brightness/set` ігнорувалися; початковий стан датчиків не публікувався | додано обробку яскравості та публікацію стану датчиків |
| `security.rules` | `triggeringItem.name` дає `null` для тригера `received command` (помилка виконання правила) | використано `triggeringItemName` |
| `runtime.cfg` | ключі `org.openhab.core.i18nProvider:*` не відповідають PID сервісу локалізації | використано `org.openhab.i18n:language`, `region`, `timezone` |

Зауваження: рядок `defaultSitemap` у `runtime.cfg` залишено як у завданні; Sitemap `demo` після запуску завантажився (REST `/rest/sitemaps`) і відкривається в Basic UI.

## 5. Скриншоти етапів виконання

Скриншоти створено 18.12.2026 із запущеного openHAB 5.2.5 (Chrome у headless-режимі); консольні скриншоти 5 і 6 відтворено з файлів `openhab.log` та виводу `mosquitto_sub` (текст у вікні терміналу), а не знято з екрана.

![Рисунок 1 — Головна сторінка налаштувань openHAB після запуску](PR04_01_home.png)

![Рисунок 2 — Settings → Things: пристрої зі статусом ONLINE](PR04_02_things.png)

![Рисунок 3 — Settings → Items: 28 елементів](PR04_03_items.png)

![Рисунок 4 — Sitemap `demo` в Basic UI](PR04_04_sitemap.png)

![Рисунок 5 — Записи правил у `openhab.log`](PR04_05_rules_log.png)

![Рисунок 6 — Вивід `mosquitto_sub` із даними симулятора](PR04_06_mosquitto_sub.png)

## 6. Тестування

### 6.1. Перевірки без запуску сервісів (виконано)

Перевірку виконано Python-скриптом над копією файлів без запуску openHAB, Docker-контейнерів і Mosquitto (попередній етап, до запуску системи):

| Перевірка | Результат |
| :--- | :--- |
| `docker-compose.yml` розбирається як YAML, містить сервіси `openhab` і `mqtt-broker` | пройдено |
| `smart_home_simulator.py` компілюється (`py_compile`) | пройдено |
| Баланс дужок `{}`, `[]`, `()` у `.things`, `.items`, `.rules`, `.sitemap` | пройдено |
| Кожен `channel=` в Items існує у Things, і кожен канал Things прив’язаний до Item | пройдено (усі канали збігаються) |
| Усі Items із `.sitemap` і `.rules` оголошені в `smarthome.items` | пройдено |
| Ім’я Sitemap `demo` збігається з іменем файлу | пройдено |
| Логіка симулятора (виклик `handle_command` із підставним MQTT-клієнтом): `ON` для світла, яскравість 80, цільова температура 23.5, рівень димера 40, споживання розетки, маршрутизація `on_message` | пройдено |

Обмеження: `docker compose config` не виконувалося, бо Docker на ПК студента не встановлено; синтаксис DSL правил без openHAB перевірити неможливо, тому його перевірено запуском правил у розділі 6.2 (правила завантажилися й спрацювали в T6–T17).

### 6.2. Тест-кейси (виконано на запущеному openHAB)

Для кожного тест-кейсу вказано очікуваний і фактичний результат. Тести виконано 18.12.2026 на ПК студента (Windows) без Docker: openHAB 5.2.5, Mosquitto, симулятор `simulator/smart_home_simulator.py` із репозиторію `iot-smart-home-taras`; прогін робив скрипт із paho-mqtt і REST API openHAB. Для T6, T7, T10–T12 симулятор запускався без випадкових спрацювань датчиків. Підсумок: з 17 тест-кейсів повністю пройдено 15, T8 не пройдено, T16 пройдено частково (температура).

| № | Тест-кейс | Кроки | Очікуваний результат | Фактичний результат |
| :--- | :--- | :--- | :--- | :--- |
| T1 | Доступність openHAB | Відкрити `http://localhost:8080` | Відкривається стартовий екран openHAB | Пройдено: `http://127.0.0.1:8080/` повертає HTTP 200, відкривається Main UI (openHAB 5.2.5, скриншот 1). |
| T2 | Статус Things | Settings → Things | Усі Things (світло ×3, димер, термостат, датчики руху й дверей, розетка) зі статусом ONLINE | Пройдено: Settings → Things показує 9 Things; на скриншоті 2 усі 8 пристроїв мають статус ONLINE. Прямий опит Things через REST потребує автентифікації й не виконувався. |
| T3 | Публікація даних симулятором | `mosquitto_sub -h localhost -t "smarthome/+/+" -v` при працюючому симуляторі | Надходять повідомлення `smarthome/thermostat/current_temp` тощо кожні ~30 с | Пройдено: за 65 с отримано 8 повідомлень у 5 темах; `smarthome/thermostat/current_temp` приходить двічі (інтервал 30 с). Вивід у скриншоті 6. |
| T4 | Керування світлом з інтерфейсу | У Sitemap увімкнути «Світло у вітальні» | В `mosquitto_sub` з’являється `smarthome/living_room_light/set ON`, потім `.../state ON`; Item стає `ON` | Пройдено з відхиленням від кроків: команду `ON` подано через REST API (`POST /rest/items/LivingRoomLight`), а не кліком у Sitemap. В MQTT з’явилися `living_room_light/set ON`, потім `.../state ON`; Item = `ON`. |
| T5 | Команда через MQTT | `mosquitto_pub -h localhost -t "smarthome/living_room_light/set" -m "ON"` | Item `LivingRoomLight` отримує стан `ON` | Пройдено, але для іншої лампи: публікація в `smarthome/bedroom_light/set` значення `ON` (клієнт paho-mqtt) змінила `BedroomLight` на `ON`. Для `living_room_light` шлях команди перевірено в T4. |
| T6 | Сценарій 1: автоосвітлення | `mosquitto_pub -h localhost -t "smarthome/motion_detector/state" -m "ON"` | У логах «Виявлено рух», «Денний режим освітлення» (06:00–22:00) або «Нічний режим освітлення»; світло у вітальні `ON`, яскравість 80 % (день) або 30 % (ніч) | Пройдено: о 04:11 (година 4, нічна гілка) лог «Виявлено рух», «Нічний режим освітлення»; `LivingRoomLight` = `ON`, яскравість 30 %. Денну гілку (80 %) не перевірено, бо тест проходив уночі. |
| T7 | Сценарій 1: автовимкнення | Після T6 чекати 5 хв без руху (датчик `OFF`) | У логах «Автоматичне вимкнення світла», `LivingRoomLight` = `OFF` | Пройдено: через 5 хв після `OFF` датчика руху (04:16:02) лог «Автоматичне вимкнення світла», `LivingRoomLight` = `OFF`. |
| T8 | Сценарій 2: клімат | `mosquitto_pub -h localhost -t "smarthome/thermostat/set" -m "23.5"` або зміна `Setpoint` у Sitemap | `TargetTemperature` = 23.5 °C; при `current_temp < target − 0.5` Item `Heating` = `ON`; оновлюється `ComfortIndex` (10 − 2·|різниця|, не менше 0) | Не пройдено повністю: команда 23.5 дійшла до симулятора, але правило «Розумне керування температурою» (спрацьовує при кожному оновленні `current_temp`) за кілька секунд повернуло `TargetTemperature` до 19.0 (нічне значення), тож 23.5 не утримується. `ComfortIndex` оновлюється (6.4). Це наслідок логіки правила, а не помилки прив’язки. |
| T9 | Аномальна температура | `mosquitto_pub -h localhost -t "smarthome/thermostat/current_temp" -m "31"` | У логах попередження «УВАГА: Дуже висока температура: 31°C» | Пройдено: лог `[WARN]` «УВАГА: Дуже висока температура: 31°C». |
| T10 | Сценарій 3: режим відсутності | Не створювати активності 2+ год (для прискорення в `security.rules` тимчасово зменшити поріг 120 хв) | `HomeMode` = `AWAY`, світло вимкнено, цільова температура 18 °C, у логах «Активація режиму відсутності» | Пройдено з тимчасово зменшеним порогом (cron щохвилини, поріг 2 хв замість 120): о 04:21:00 лог «Активація режиму відсутності (без активності 3 хв)», `HomeMode` = `AWAY`, світло вимкнено, `TargetTemperature` = 18.0. Після тесту пороги повернено до 15 хв / 120 хв. |
| T11 | Повернення додому | Після T10 створити активність (датчик руху `ON`) і дочекатися запуску cron-правила | `HomeMode` = `HOME`, цільова температура 21 °C, у логах «Повернення додому виявлено» | Пройдено: у 04:22:00 лог «Повернення додому виявлено», `HomeMode` = `HOME`. Цільову температуру 21 °C правило відновлює, але одразу після цього правило клімату змінило її до 19.0 (нічне значення). |
| T12 | Контроль дверей | `mosquitto_pub -h localhost -t "smarthome/door_sensor/state" -m "OPEN"` | У логах «Двері відчинено»; у режимі `AWAY` — попередження та ввімкнення всього світла; через 5 хв при відчинених дверях — попередження «Двері відчинені більше 5 хвилин!» | Пройдено: «Двері відчинено»; у режимі `AWAY` — `[WARN]` «УВАГА: Двері відчинено в режимі відсутності!» і всі три лампи `ON`; через 5 хв `[WARN]` «Двері відчинені більше 5 хвилин!». |
| T13 | Контроль енергоспоживання | `mosquitto_pub -h localhost -t "smarthome/smart_socket/power" -m "250"` | Лог «Критичне споживання! Вимкнення розетки»; `SmartSocket` отримує команду `OFF` | Пройдено: лог «Високе споживання розетки: 250 Вт» і `[WARN]` «Критичне споживання! Вимкнення розетки»; `SmartSocket` = `OFF`. |
| T14 | Керування всім освітленням | Увімкнути `AllLights` | Три лампи `ON`, яскравість 70 %; у логах «Команда для всього освітлення: ON» | Пройдено: після `ON` усі три лампи `ON`, яскравість 70 %; лог «Команда для всього освітлення: ON». |
| T15 | Димер кухні | Увімкнути «Димер кухні» | Рівень зростає кроками 20 → 80 %; у логах «Димер кухні: плавне ввімкнення» і «досягнуто рівня 80 %» | Пройдено: в MQTT `kitchen_dimmer/level/set` отримав 20, 30, 40, 50, 60, 70, 80; `KitchenDimmerLevel` = 80; логи «плавне ввімкнення» і «досягнуто рівня 80 %». |
| T16 | Сценарні режими | У Sitemap вибрати «Ранок», «День», «Вечір», «Ніч» | Для кожного режиму виконуються дії з `scenes.rules`; у логах «Активація сценарію: <ім’я>» | Пройдено щодо логів і ламп: для MORNING, DAY, EVENING, NIGHT є «Активація сценарію»; лампи — `ON`, `OFF`, `ON`, `OFF`. Цільова температура за сценаріями не утримується: після кожного сценарію правило клімату встановлювало 19.0. |
| T17 | Вечірній і нічний режими | Дочекатися 19:00 і 23:00 (або змінити cron) | О 19:00 `HomeMode` = `EVENING`, о 23:00 — `NIGHT` і світло вимкнено | Пройдено зі зміною cron (19:00/23:00 замінено на найближчі хвилини, після тесту повернено): о 04:32 `HomeMode` = `EVENING`, вітальня `ON` 60 %; о 04:34 `HomeMode` = `NIGHT`, світло `OFF`. |

### 6.3. Аналіз логів

У `openhab.log` зафіксовано записи всіх п’яти категорій: `Lighting` (рух, автовимкнення, команди для всього освітлення, димер, вечірній і нічний режими), `Climate` (зміна температури, попередження про 31 °C), `Security` (активність, режим відсутності, повернення, двері), `Energy` (високе й критичне споживання), `Scenes` (активація сценаріїв). Фрагмент наведено в скриншоті 5.

Спостереження, важливі для оцінки роботи:

1. Правило «Розумне керування температурою» постійно перезаписує `TargetTemperature` значеннями за часом доби (вночі 19.0, при відсутності 17.0), тому ручне значення (T8) і температура сценаріїв (T16) не зберігаються. Для утримання потрібен окремий Item-перемикач ручного режиму.
2. У вихідному коді `security.rules` змінна `triggeringItem.name` повертала `null` для тригера `received command`, тому правило «Відстеження активності» завершувалося помилкою. Виправлено на `triggeringItemName`.
3. Базовий `docker-compose.yml` вказує openHAB 4.1.0, а тести проведено на 5.2.5 (розпакований дистрибутив Windows); конфігурація без змін працює в обох випадках, окрім розділу 4.12.
4. У дистрибутиві Windows додатки не встановлюються автоматично: до `addons.cfg` додано `ui = basic` (Basic UI для Sitemap) поряд з `binding = mqtt`.

## 7. Розширення функціональності

**Розумний димер кухні (завдання 8.1).** Додано пристрій `kitchen_dimmer` у такому порядку: симулятор (теми `smarthome/kitchen_dimmer/state`, `.../level`, `.../set`, `.../level/set`), Thing `kitchen_dimmer` із каналами `power` і `level`, Items `KitchenDimmerPower` і `KitchenDimmerLevel`, елементи в Sitemap «Кухня», правило «Плавне ввімкнення димера кухні» (рівень підвищується кроками 20–80 % з паузою 300 мс).

**Сценарні режими (завдання 8.2).** Додано Item `SceneMode`, правило «Сценарні режими» (`scenes.rules`) і вибір режиму `Selection` у Sitemap («Ранок», «День», «Вечір», «Ніч»).

Розширення перевірено на запущеній системі (розділ 6.2): димер кухні — T15 пройдено (рівень 20→80 %, логи «плавне ввімкнення» і «досягнуто рівня 80 %»); сценарні режими — T16 пройдено частково (журнал і стан ламп відповідають сценаріям, але цільова температура сценаріїв не утримується через правило клімату).

## 8. Контрольні запитання

1. **Різниця між Things, Items та Channels.** Thing — це пристрій або сервіс (наприклад, MQTT-лампа); Channel — окрема функція Thing (увімкнення, яскравість) із темами стану й команди; Item — логічний елемент, який зв’язується з Channel і використовується в правилах та інтерфейсі.
2. **Як працюють правила.** Правило складається з тригера (зміна або команда Item, cron-час, системна подія) і тіла; воно виконується, коли тригер спрацював, і може надсилати команди, оновлювати стани та створювати таймери.
3. **Переваги MQTT.** Легкий протокол «публікація — підписка» з малими накладними витратами, слабкий зв’язок між пристроями й системою, рівні QoS, прапорець retain та LWT.
4. **Енергоефективність.** Автоматичне вимкнення світла за відсутності руху, температурні режими за часом доби й присутністю, режим відсутності, контроль споживання розеток.
5. **Проблеми безпеки.** Незахищений MQTT без автентифікації й шифрування, слабкі паролі, відкриті порти, застарілі прошивки, витік даних про присутність мешканців.
6. **Масштабування.** Додавання нових Things і Items за шаблоном, використання груп і узгоджених назв тем, винесення спільної логіки в правила на групах, за потреби — кластер брокерів.
7. **Методи налагодження та моніторингу.** `mosquitto_sub`/`mosquitto_pub`, `openhab.log`, події Items у Settings, `logInfo`/`logWarn` у правилах; у цій роботі застосовано статичні перевірки (розділ 6.1), `mosquitto_sub`/`mosquitto_pub` і клієнт paho-mqtt, REST API openHAB та аналіз `openhab.log` (розділи 6.2–6.3).

## 9. Висновки

**Досягнуті результати.** Підготовлено повну конфігурацію системи розумного будинку для openHAB 4.1.0: `docker-compose.yml`, `runtime.cfg`, Things із семи MQTT-пристроїв і димера, Items із групами, чотири файли правил, Sitemap і Python-симулятор. Конфігурацію спершу перевірено на узгодженість (канали, Items, Sitemap) і синтаксичний баланс, потім систему запущено на ПК студента **без Docker** на openHAB 5.2.5 (а не 4.1.0 із `docker-compose.yml`), з Mosquitto і симулятором: усі пристрої на сторінці Things мають статус ONLINE, виконано 17 тест-кейсів (15 пройдено, T8 не пройдено, T16 пройдено частково), створено 6 скриншотів.

**Проблеми та їх вирішення.** У наведених у завданні фрагментах виявлено ряд помилок (діапазони в `switch`, приведення типів на `NULL`, вічне повернення з режиму відсутності, сумісність paho-mqtt 2.x); їх виправлено (розділ 4.12). Під час тестів виявлено й виправлено `triggeringItem.name` (на `triggeringItemName`) у `security.rules`; правило клімату перезаписує цільову температуру (T8, T16), що залишено як у завданні.

**Пропозиції для покращення.** Увімкнути автентифікацію й TLS у Mosquitto; винести пороги (120 хв, 200 Вт, температурні режими) в окремі Items; узгодити правило сценаріїв із правилом клімату, яке перезаписує цільову температуру; додати збереження історії (InfluxDB/Grafana) і HABPanel.

## 10. Декларація використання ШІ

- **Назва інструменту ШІ:** Claude (Anthropic).
- **Мета використання:** налагодження коду; довідкова інформація; форматування звітів і документації.
- **Текстовий запит (промпт):** [заповнює студент]
- **Які фрагменти згенерованого контенту увійшли до роботи:** виправлення й адаптація конфігураційних файлів openHAB та симулятора (розділ 4), текст і структура цього звіту (розділи 1–9).
- **Власне доопрацювання (що перевірено й змінено самостійно):** [заповнює студент]
