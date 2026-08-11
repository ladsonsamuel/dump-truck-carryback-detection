#include <Wire.h>
#include <MPU6050.h>

MPU6050 mpu;

// =====================================
// SCRAPER
// =====================================

const int dirPin1  = 2;
const int stepPin1 = 3;

const int dirPin2  = 4;
const int stepPin2 = 5;

const int pulseDelay = 700;

// =====================================
// BTS7960
// =====================================

const int LPWM = 6;
const int RPWM = 7;

// =====================================
// ANGLE LIMITS
// =====================================

const float BED_UP_MIN   = 100.0;
const float BED_UP_MAX   = 125.0;

const float BED_DOWN_MIN = 176.0;
const float BED_DOWN_MAX = 180.0;

// =====================================

float getInclination()
{
  int16_t ax, ay, az;

  mpu.getAcceleration(
    &ax,
    &ay,
    &az
  );

  float magnitude =
    sqrt(
      (float)ax * ax +
      (float)ay * ay +
      (float)az * az
    );

  if(magnitude == 0)
  {
    return 0;
  }

  float ratio =
    (float)az / magnitude;

  ratio = constrain(
    ratio,
    -1.0,
    1.0
  );

  float angle =
    acos(ratio) *
    180.0 /
    PI;

  return angle;
}

// =====================================

void stopActuator()
{
  analogWrite(RPWM, 0);
  analogWrite(LPWM, 0);
}

// =====================================

void raiseBed()
{
  Serial.println("BED_RAISING");

  analogWrite(RPWM, 255);
  analogWrite(LPWM, 0);

  unsigned long startTime =
    millis();

  while (true)
  {
    float angle =
      getInclination();

    Serial.print("Angle = ");
    Serial.println(angle);

    if (
      angle >= BED_UP_MIN &&
      angle <= BED_UP_MAX
    )
    {
      stopActuator();

      Serial.println(
        "BED_UP_DONE"
      );

      return;
    }

    if (
      millis() - startTime >
      30000
    )
    {
      stopActuator();

      Serial.println(
        "BED_UP_TIMEOUT"
      );

      return;
    }

    delay(50);
  }
}

// =====================================

void lowerBed()
{
  Serial.println("BED_LOWERING");

  analogWrite(RPWM, 0);
  analogWrite(LPWM, 255);

  unsigned long startTime =
    millis();

  while (true)
  {
    float angle =
      getInclination();

    Serial.print("Angle = ");
    Serial.println(angle);

    if (
      angle >= BED_DOWN_MIN &&
      angle <= BED_DOWN_MAX
    )
    {
      stopActuator();

      Serial.println(
        "BED_DOWN_DONE"
      );

      Serial.println(
        "SYSTEM_COMPLETE"
      );

      return;
    }

    if (
      millis() - startTime >
      30000
    )
    {
      stopActuator();

      Serial.println(
        "BED_DOWN_TIMEOUT"
      );

      return;
    }

    delay(50);
  }
}

// =====================================

void stepBoth()
{
  digitalWrite(stepPin1, HIGH);
  digitalWrite(stepPin2, HIGH);

  delayMicroseconds(
    pulseDelay
  );

  digitalWrite(stepPin1, LOW);
  digitalWrite(stepPin2, LOW);

  delayMicroseconds(
    pulseDelay
  );
}

// =====================================

void runScraper()
{
  Serial.println(
    "SCRAPER_START"
  );

  // ==========================
  // FORWARD SCRAPE
  // ==========================

  digitalWrite(
    dirPin1,
    LOW
  );

  digitalWrite(
    dirPin2,
    LOW
  );

  unsigned long startTime =
    millis();

  while (
    millis() - startTime <
    5800
  )
  {
    stepBoth();
  }

  // ==========================
  // RETURN HOME
  // ==========================

  digitalWrite(
    dirPin1,
    HIGH
  );

  digitalWrite(
    dirPin2,
    HIGH
  );

  startTime = millis();

  while (
    millis() - startTime <
    5800
  )
  {
    stepBoth();
  }

  Serial.println(
    "SCRAPER_DONE"
  );
}
// =====================================

void setup()
{
  Serial.begin(9600);

  Wire.begin();

  mpu.initialize();

  pinMode(dirPin1, OUTPUT);
  pinMode(stepPin1, OUTPUT);

  pinMode(dirPin2, OUTPUT);
  pinMode(stepPin2, OUTPUT);

  pinMode(RPWM, OUTPUT);
  pinMode(LPWM, OUTPUT);

  stopActuator();

  if (
    mpu.testConnection()
  )
  {
    Serial.println(
      "MPU6050_OK"
    );
  }
  else
  {
    Serial.println(
      "MPU6050_FAIL"
    );
  }

  Serial.println(
    "READY"
  );
}

// =====================================

void loop()
{
  if (
    Serial.available()
  )
  {
    String cmd =
      Serial.readStringUntil(
        '\n'
      );

    cmd.trim();

    if (
      cmd ==
      "RAISE_BED"
    )
    {
      raiseBed();
    }

    else if (
      cmd ==
      "SCRAPE"
    )
    {
      runScraper();
    }

    else if (
      cmd ==
      "LOWER_BED"
    )
    {
      lowerBed();
    }
  }
}