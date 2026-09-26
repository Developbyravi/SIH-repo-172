#include <Arduino.h>
#include "test_audio.h"

// ============================================================
// PARAMETERS - MUST MATCH PYTHON
// ============================================================

#define SR              16000
#define AUDIO_SAMPLES   16000

#define N_FFT           400
#define HOP             160
#define N_FRAMES        101

#define N_MELS          128
#define N_MFCC          20

#define PI_F 3.14159265358979323846f

// ============================================================
// PSRAM ARRAYS
// ============================================================

// DFT lookup tables
// 201 bins x 400 samples x 2 arrays
float *cosTable;
float *sinTable;

// Mel filterbank
// 128 filters x 201 FFT bins
float *melTable;

// Temporary buffers
float *windowed;
float *powerSpectrum;

// Mel spectrogram
float *melDB;

// MFCC
float *mfcc;

// ============================================================
// PYTHON REFERENCE
// hey_isro_103.wav
// Frame 0
// ============================================================

const float PYTHON_MFCC[20] = {

    -334.57385254f,
      99.16584778f,
      23.42039490f,
      22.80525589f,
      16.55722046f,
      13.40574455f,
       8.93715096f,
       8.52555752f,
       8.01868248f,
       6.47247219f,
       4.98420763f,
       4.65152550f,
       4.93454266f,
       5.03030777f,
       2.06605577f,
       4.09766006f,
       4.35003090f,
       2.39383125f,
       2.26991153f,
       2.80779719f
};

// ============================================================
// HZ <-> MEL
// librosa default: Slaney mel scale
// ============================================================

float hzToMel(float hz)
{
    return 2595.0f *
           log10f(
               1.0f + hz / 700.0f
           );
}

float melToHz(float mel)
{
    return 700.0f *
           (
               powf(
                   10.0f,
                   mel / 2595.0f
               ) - 1.0f
           );
}

// ============================================================
// INITIALIZE DFT TABLE
// ============================================================

void initializeDFTTable()
{
    Serial.println(
        "Creating DFT lookup table..."
    );

    cosTable = (float*)ps_malloc(
        (N_FFT / 2 + 1) *
        N_FFT *
        sizeof(float)
    );

    sinTable = (float*)ps_malloc(
        (N_FFT / 2 + 1) *
        N_FFT *
        sizeof(float)
    );

    if (!cosTable || !sinTable)
    {
        Serial.println(
            "ERROR: DFT table PSRAM allocation failed"
        );

        while (1)
            delay(1000);
    }

    for (int k = 0;
         k <= N_FFT / 2;
         k++)
    {
        for (int n = 0;
             n < N_FFT;
             n++)
        {
            float angle =
                2.0f *
                PI_F *
                k *
                n /
                N_FFT;

            int index =
                k * N_FFT + n;

            cosTable[index] =
                cosf(angle);

            sinTable[index] =
                sinf(angle);
        }
    }

    Serial.println(
        "DFT table ready."
    );
}

// ============================================================
// HANN WINDOW
// librosa/scipy periodic Hann
// ============================================================

float hann(int n)
{
    return 0.5f *
           (
               1.0f -
               cosf(
                   2.0f *
                   PI_F *
                   n /
                   N_FFT
               )
           );
}

// ============================================================
// INITIALIZE MEL FILTERBANK
// ============================================================

void initializeMelTable()
{
    Serial.println(
        "Creating Mel filterbank..."
    );

    melTable = (float*)ps_malloc(
        N_MELS *
        (N_FFT / 2 + 1) *
        sizeof(float)
    );

    if (!melTable)
    {
        Serial.println(
            "ERROR: Mel table PSRAM allocation failed"
        );

        while (1)
            delay(1000);
    }

    float melMin =
        hzToMel(0.0f);

    float melMax =
        hzToMel(SR / 2.0f);

    float step =
        (
            melMax -
            melMin
        ) /
        (N_MELS + 1);

    for (int m = 0;
         m < N_MELS;
         m++)
    {
        float leftMel =
            melMin +
            m * step;

        float centerMel =
            melMin +
            (m + 1) * step;

        float rightMel =
            melMin +
            (m + 2) * step;

        float leftHz =
            melToHz(leftMel);

        float centerHz =
            melToHz(centerMel);

        float rightHz =
            melToHz(rightMel);

        float enorm =
            2.0f /
            (
                rightHz -
                leftHz
            );

        for (int k = 0;
             k <= N_FFT / 2;
             k++)
        {
            float freq =
                (
                    (float)k *
                    SR
                ) /
                N_FFT;

            float weight = 0.0f;

            if (
                freq >= leftHz &&
                freq <= centerHz
            )
            {
                if (
                    centerHz >
                    leftHz
                )
                {
                    weight =
                        (
                            freq -
                            leftHz
                        ) /
                        (
                            centerHz -
                            leftHz
                        );
                }
            }
            else if (
                freq > centerHz &&
                freq <= rightHz
            )
            {
                if (
                    rightHz >
                    centerHz
                )
                {
                    weight =
                        (
                            rightHz -
                            freq
                        ) /
                        (
                            rightHz -
                            centerHz
                        );
                }
            }

            weight *= enorm;

            if (weight < 0.0f)
                weight = 0.0f;

            melTable[
                m *
                (N_FFT / 2 + 1) +
                k
            ] = weight;
        }
    }

    Serial.println(
        "Mel filterbank ready."
    );
}

// ============================================================
// ALLOCATE BUFFERS
// ============================================================

void allocateBuffers()
{
    windowed = (float*)ps_malloc(
        N_FFT *
        sizeof(float)
    );

    powerSpectrum = (float*)ps_malloc(
        (N_FFT / 2 + 1) *
        sizeof(float)
    );

    melDB = (float*)ps_malloc(
        N_FRAMES *
        N_MELS *
        sizeof(float)
    );

    mfcc = (float*)ps_malloc(
        N_FRAMES *
        N_MFCC *
        sizeof(float)
    );

    if (
        !windowed ||
        !powerSpectrum ||
        !melDB ||
        !mfcc
    )
    {
        Serial.println(
            "ERROR: Buffer allocation failed"
        );

        while (1)
            delay(1000);
    }

    Serial.println(
        "Buffers allocated."
    );
}

// ============================================================
// CALCULATE ONE FRAME POWER SPECTRUM
// ============================================================

void calculatePowerSpectrum(
    int frame
)
{
    int start =
        frame *
        HOP -
        N_FFT / 2;

    // --------------------------------------------------------
    // Window + center padding
    // --------------------------------------------------------

    for (int n = 0;
         n < N_FFT;
         n++)
    {
        int index =
            start + n;

        float sample = 0.0f;

        if (
            index >= 0 &&
            index < AUDIO_SAMPLES
        )
        {
            sample =
                test_audio[index];
        }

        windowed[n] =
            sample *
            hann(n);
    }

    // --------------------------------------------------------
    // DFT only 0..200 bins
    // --------------------------------------------------------

    for (int k = 0;
         k <= N_FFT / 2;
         k++)
    {
        float realSum = 0.0f;
        float imagSum = 0.0f;

        int tableBase =
            k * N_FFT;

        for (int n = 0;
             n < N_FFT;
             n++)
        {
            float x =
                windowed[n];

            float c =
                cosTable[
                    tableBase + n
                ];

            float s =
                sinTable[
                    tableBase + n
                ];

            // FFT convention:
            // exp(-j angle)

            realSum +=
                x * c;

            imagSum -=
                x * s;
        }

        powerSpectrum[k] =
            realSum * realSum +
            imagSum * imagSum;
    }
}

// ============================================================
// MEL SPECTROGRAM
// ============================================================

void calculateMelSpectrogram()
{
    Serial.println();
    Serial.println(
        "Calculating 101 frames..."
    );

    for (int frame = 0;
         frame < N_FRAMES;
         frame++)
    {
        calculatePowerSpectrum(
            frame
        );

        for (int m = 0;
             m < N_MELS;
             m++)
        {
            float energy = 0.0f;

            int base =
                m *
                (
                    N_FFT / 2 + 1
                );

            for (int k = 0;
                 k <= N_FFT / 2;
                 k++)
            {
                energy +=
                    powerSpectrum[k] *
                    melTable[base + k];
            }

            if (energy < 1e-10f)
                energy = 1e-10f;

            melDB[
                frame * N_MELS +
                m
            ] = energy;
        }

        if (
            frame == 0 ||
            frame == 25 ||
            frame == 50 ||
            frame == 75 ||
            frame == 100
        )
        {
            Serial.print(
                "Frame "
            );

            Serial.print(frame);

            Serial.println(
                " complete"
            );
        }
    }
}

// ============================================================
// POWER TO DB
//
// IMPORTANT:
//
// librosa.feature.mfcc() internally calls:
//
// power_to_db(melspectrogram(...))
//
// default ref = 1.0
// default top_db = 80
//
// top_db clipping is relative to GLOBAL maximum.
// ============================================================

void powerToDB()
{
    Serial.println();
    Serial.println(
        "Applying power_to_db..."
    );

    float globalMaxDB =
        -100000.0f;

    // --------------------------------------------------------
    // First find maximum dB
    // --------------------------------------------------------

    for (int frame = 0;
         frame < N_FRAMES;
         frame++)
    {
        for (int m = 0;
             m < N_MELS;
             m++)
        {
            float power =
                melDB[
                    frame * N_MELS +
                    m
                ];

            if (power < 1e-10f)
                power = 1e-10f;

            // ref = 1.0
            float db =
                10.0f *
                log10f(power);

            if (
                db >
                globalMaxDB
            )
            {
                globalMaxDB =
                    db;
            }
        }
    }

    Serial.print(
        "Global max dB: "
    );

    Serial.println(
        globalMaxDB,
        6
    );

    // --------------------------------------------------------
    // Convert and top_db clip
    // --------------------------------------------------------

    for (int frame = 0;
         frame < N_FRAMES;
         frame++)
    {
        for (int m = 0;
             m < N_MELS;
             m++)
        {
            int index =
                frame * N_MELS +
                m;

            float power =
                melDB[index];

            if (power < 1e-10f)
                power = 1e-10f;

            float db =
                10.0f *
                log10f(power);

            float floorDB =
                globalMaxDB -
                80.0f;

            if (db < floorDB)
                db = floorDB;

            melDB[index] =
                db;
        }
    }
}

// ============================================================
// DCT-II ORTHO
// ============================================================

void calculateMFCC()
{
    Serial.println();
    Serial.println(
        "Calculating MFCC..."
    );

    for (int frame = 0;
         frame < N_FRAMES;
         frame++)
    {
        for (int k = 0;
             k < N_MFCC;
             k++)
        {
            float sum = 0.0f;

            for (int n = 0;
                 n < N_MELS;
                 n++)
            {
                float angle =
                    PI_F *
                    k *
                    (
                        2.0f * n +
                        1.0f
                    ) /
                    (
                        2.0f *
                        N_MELS
                    );

                sum +=
                    melDB[
                        frame * N_MELS +
                        n
                    ] *
                    cosf(angle);
            }

            float scale;

            if (k == 0)
            {
                scale =
                    sqrtf(
                        1.0f /
                        N_MELS
                    );
            }
            else
            {
                scale =
                    sqrtf(
                        2.0f /
                        N_MELS
                    );
            }

            mfcc[
                frame * N_MFCC +
                k
            ] =
                sum * scale;
        }
    }
}

// ============================================================
// PRINT FRAME 0
// ============================================================

void printFrame0()
{
    Serial.println();
    Serial.println(
        "=========================================="
    );

    Serial.println(
        "ESP32 MFCC FRAME 0"
    );

    Serial.println(
        "=========================================="
    );

    for (int i = 0;
         i < N_MFCC;
         i++)
    {
        Serial.print(
            "MFCC["
        );

        if (i < 10)
            Serial.print("0");

        Serial.print(i);

        Serial.print(
            "] = "
        );

        Serial.println(
            mfcc[i],
            8
        );
    }
}

// ============================================================
// COMPARE WITH PYTHON
// ============================================================

void compareMFCC()
{
    Serial.println();
    Serial.println(
        "=========================================="
    );

    Serial.println(
        "PYTHON vs ESP32"
    );

    Serial.println(
        "=========================================="
    );

    float maxDiff = 0.0f;
    float totalDiff = 0.0f;

    for (int i = 0;
         i < N_MFCC;
         i++)
    {
        float pythonValue =
            PYTHON_MFCC[i];

        float espValue =
            mfcc[i];

        float diff =
            fabsf(
                pythonValue -
                espValue
            );

        if (diff > maxDiff)
            maxDiff = diff;

        totalDiff += diff;

        Serial.print(i);

        Serial.print(
            " | Python = "
        );

        Serial.print(
            pythonValue,
            5
        );

        Serial.print(
            " | ESP32 = "
        );

        Serial.print(
            espValue,
            5
        );

        Serial.print(
            " | Diff = "
        );

        Serial.println(
            diff,
            5
        );
    }

    float avgDiff =
        totalDiff /
        N_MFCC;

    Serial.println();

    Serial.print(
        "Maximum difference: "
    );

    Serial.println(
        maxDiff,
        6
    );

    Serial.print(
        "Average difference: "
    );

    Serial.println(
        avgDiff,
        6
    );

    Serial.println();

    if (maxDiff < 1.0f)
    {
        Serial.println(
            "RESULT: VERY GOOD MATCH"
        );
    }
    else if (maxDiff < 5.0f)
    {
        Serial.println(
            "RESULT: CLOSE MATCH"
        );
    }
    else
    {
        Serial.println(
            "RESULT: MFCC MISMATCH"
        );
    }
}

// ============================================================
// SETUP
// ============================================================

void setup()
{
    Serial.begin(115200);

    delay(2000);

    Serial.println();
    Serial.println(
        "=========================================="
    );

    Serial.println(
        "HEY ISRO - FAST MFCC COMPARISON"
    );

    Serial.println(
        "=========================================="
    );

    Serial.println(
        "Audio: hey_isro_103.wav"
    );

    Serial.println(
        "Sample rate: 16000 Hz"
    );

    Serial.println(
        "Samples: 16000"
    );

    Serial.println(
        "FFT: 400"
    );

    Serial.println(
        "Hop: 160"
    );

    Serial.println(
        "Frames: 101"
    );

    Serial.println(
        "Mel filters: 128"
    );

    Serial.println(
        "MFCC: 20"
    );

    Serial.println();

    if (!psramFound())
    {
        Serial.println(
            "ERROR: PSRAM NOT FOUND"
        );

        while (1)
            delay(1000);
    }

    Serial.println(
        "PSRAM detected."
    );

    Serial.print(
        "Free PSRAM: "
    );

    Serial.println(
        ESP.getFreePsram()
    );

    // --------------------------------------------------------
    // Allocate
    // --------------------------------------------------------

    allocateBuffers();

    initializeDFTTable();

    initializeMelTable();

    Serial.print(
        "Free PSRAM after tables: "
    );

    Serial.println(
        ESP.getFreePsram()
    );

    // --------------------------------------------------------
    // MFCC
    // --------------------------------------------------------

    unsigned long start =
        micros();

    calculateMelSpectrogram();

    Serial.print(
        "Mel calculation time: "
    );

    Serial.print(
        micros() - start
    );

    Serial.println(
        " us"
    );

    // --------------------------------------------------------

    start =
        micros();

    powerToDB();

    Serial.print(
        "dB calculation time: "
    );

    Serial.print(
        micros() - start
    );

    Serial.println(
        " us"
    );

    // --------------------------------------------------------

    start =
        micros();

    calculateMFCC();

    Serial.print(
        "MFCC calculation time: "
    );

    Serial.print(
        micros() - start
    );

    Serial.println(
        " us"
    );

    // --------------------------------------------------------
    // Results
    // --------------------------------------------------------

    printFrame0();

    compareMFCC();

    Serial.println();
    Serial.println(
        "=========================================="
    );

    Serial.println(
        "TEST COMPLETE"
    );

    Serial.println(
        "=========================================="
    );
}

// ============================================================
// LOOP
// ============================================================

void loop()
{
    delay(5000);
}