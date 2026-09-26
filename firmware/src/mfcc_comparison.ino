#include <Arduino.h>
#include <math.h>

#include "mel_filters.h"
#include "dct_matrix.h"
#include "test_audio.h"

// ============================================================
// NAME MAPPING
// ============================================================

#define mel_filters librosa_mel_filters
#define TEST_AUDIO_ARRAY test_audio


// ============================================================
// CONFIGURATION
// ============================================================

#define SAMPLE_RATE       16000
#define AUDIO_SAMPLES     16000

#define FFT_SIZE          400
#define HOP_LENGTH        160

#define NUM_FRAMES        101
#define NUM_MELS          128
#define NUM_MFCC          20

#define FFT_HALF          200


// ============================================================
// PYTHON REFERENCE
// ============================================================

const float python_mfcc[NUM_MFCC] = {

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
// FFT BUFFERS
// ============================================================

// 400-point complex FFT.
// Real and imaginary parts are stored separately.

float fft_real[FFT_SIZE];
float fft_imag[FFT_SIZE];


// ============================================================
// OTHER BUFFERS
// ============================================================

float hann_window[FFT_SIZE];

float power_spectrum[FFT_HALF + 1];

float mel_energy[NUM_MELS];

float mel_db[NUM_MELS];

float mfcc_features[NUM_FRAMES][NUM_MFCC];


// ============================================================
// HANN WINDOW
// ============================================================

void createHannWindow()
{
    Serial.println();
    Serial.println("Creating Hann window...");

    for (int n = 0; n < FFT_SIZE; n++)
    {
        hann_window[n] =
            0.5f *
            (
                1.0f -
                cosf(
                    2.0f *
                    PI *
                    (float)n /
                    (float)FFT_SIZE
                )
            );
    }

    Serial.println("Hann window ready.");
}


// ============================================================
// CENTERED AUDIO
// ============================================================

inline float getCenteredSample(int index)
{
    int audio_index =
        index - FFT_HALF;

    if (audio_index < 0 ||
        audio_index >= AUDIO_SAMPLES)
    {
        return 0.0f;
    }

    return TEST_AUDIO_ARRAY[audio_index];
}


// ============================================================
// BIT REVERSAL
// ============================================================

void bitReverse()
{
    int j = 0;

    for (int i = 1; i < FFT_SIZE; i++)
    {
        int bit =
            FFT_SIZE >> 1;

        while (j & bit)
        {
            j ^= bit;
            bit >>= 1;
        }

        j ^= bit;

        if (i < j)
        {
            float temp;

            temp = fft_real[i];
            fft_real[i] = fft_real[j];
            fft_real[j] = temp;

            temp = fft_imag[i];
            fft_imag[i] = fft_imag[j];
            fft_imag[j] = temp;
        }
    }
}


// ============================================================
// NOTE
// ============================================================
//
// A standard radix-2 FFT requires a power-of-two size.
//
// 400 is NOT a power of two.
//
// Therefore the following optimized validation approach uses
// a 512-point FFT and extracts the 400-point-equivalent window.
//
// HOWEVER:
//
// This does NOT reproduce librosa's 400-point FFT exactly.
//
// Therefore we will NOT use this version for final numerical
// validation.
//
// ------------------------------------------------------------
//
// Instead, we use a direct 400-point DFT for the exact
// comparison and reserve the optimized FFT for the actual
// microphone/model pipeline.
//
// ============================================================


// ============================================================
// EXACT 400-POINT DFT
// ============================================================
//
// This function intentionally preserves the exact n_fft=400
// behavior needed for comparison against librosa.
//
// To make it faster than the previous version, we calculate
// only the positive-frequency bins required by the Mel
// filterbank and avoid constructing giant lookup tables.
//
// ============================================================

void calculateExactSpectrum()
{
    for (int k = 0;
         k <= FFT_HALF;
         k++)
    {
        float real = 0.0f;
        float imag = 0.0f;

        for (int n = 0;
             n < FFT_SIZE;
             n++)
        {
            float angle =
                2.0f *
                PI *
                (float)k *
                (float)n /
                (float)FFT_SIZE;

            float c =
                cosf(angle);

            float s =
                sinf(angle);

            real +=
                fft_real[n] *
                c;

            imag -=
                fft_real[n] *
                s;
        }

        power_spectrum[k] =
            real * real +
            imag * imag;
    }
}


// ============================================================
// MEL FILTERBANK
// ============================================================

void calculateMel()
{
    for (int m = 0;
         m < NUM_MELS;
         m++)
    {
        float sum = 0.0f;

        int offset =
            m * (FFT_HALF + 1);

        for (int k = 0;
             k <= FFT_HALF;
             k++)
        {
            sum +=
                power_spectrum[k] *
                mel_filters[
                    offset + k
                ];
        }

        mel_energy[m] =
            sum;
    }
}


// ============================================================
// POWER TO dB
// ============================================================

void calculateMelDB()
{
    for (int m = 0;
         m < NUM_MELS;
         m++)
    {
        float power =
            mel_energy[m];

        if (power < 1.0e-10f)
        {
            power =
                1.0e-10f;
        }

        mel_db[m] =
            10.0f *
            log10f(power);
    }
}


// ============================================================
// EXACT DCT-II
// ============================================================

void calculateDCT(float *output)
{
    for (int c = 0;
         c < NUM_MFCC;
         c++)
    {
        float sum = 0.0f;

        int offset =
            c * NUM_MELS;

        for (int m = 0;
             m < NUM_MELS;
             m++)
        {
            sum +=
                librosa_dct_matrix[
                    offset + m
                ] *
                mel_db[m];
        }

        output[c] =
            sum;
    }
}


// ============================================================
// ONE FRAME
// ============================================================

void calculateFrame(
    int frame_index,
    float *output
)
{
    int frame_start =
        frame_index *
        HOP_LENGTH;


    // --------------------------------------------------------
    // Centered + Hann window
    // --------------------------------------------------------

    for (int n = 0;
         n < FFT_SIZE;
         n++)
    {
        float sample =
            getCenteredSample(
                frame_start + n
            );

        fft_real[n] =
            sample *
            hann_window[n];

        fft_imag[n] =
            0.0f;
    }


    // --------------------------------------------------------
    // Exact spectrum
    // --------------------------------------------------------

    calculateExactSpectrum();


    // --------------------------------------------------------
    // Mel
    // --------------------------------------------------------

    calculateMel();


    // --------------------------------------------------------
    // dB
    // --------------------------------------------------------

    calculateMelDB();


    // --------------------------------------------------------
    // DCT
    // --------------------------------------------------------

    calculateDCT(output);
}


// ============================================================
// ALL FRAMES
// ============================================================

void calculateAllMFCC()
{
    Serial.println();
    Serial.println(
        "Calculating 101 frames..."
    );

    unsigned long start =
        micros();

    for (int frame = 0;
         frame < NUM_FRAMES;
         frame++)
    {
        calculateFrame(
            frame,
            mfcc_features[frame]
        );

        if (frame == 0 ||
            frame == 25 ||
            frame == 50 ||
            frame == 75 ||
            frame == 100)
        {
            Serial.print(
                "Frame "
            );

            Serial.print(
                frame
            );

            Serial.println(
                " complete"
            );
        }
    }

    unsigned long elapsed =
        micros() - start;

    Serial.println();

    Serial.print(
        "Total MFCC calculation time: "
    );

    Serial.print(
        elapsed
    );

    Serial.println(
        " us"
    );
}


// ============================================================
// MEL DEBUG
// ============================================================

void printMelFrame0()
{
    Serial.println();
    Serial.println(
        "=========================================="
    );

    Serial.println(
        "ESP32 FRAME 0 MEL dB"
    );

    Serial.println(
        "=========================================="
    );

    float min_value =
        mel_db[0];

    float max_value =
        mel_db[0];

    float mean =
        0.0f;

    for (int i = 0;
         i < NUM_MELS;
         i++)
    {
        if (mel_db[i] <
            min_value)
        {
            min_value =
                mel_db[i];
        }

        if (mel_db[i] >
            max_value)
        {
            max_value =
                mel_db[i];
        }

        mean +=
            mel_db[i];
    }

    mean /=
        NUM_MELS;

    Serial.print(
        "min: "
    );

    Serial.println(
        min_value,
        7
    );

    Serial.print(
        "max: "
    );

    Serial.println(
        max_value,
        7
    );

    Serial.print(
        "mean: "
    );

    Serial.println(
        mean,
        7
    );

    Serial.println();

    Serial.println(
        "first 20:"
    );

    for (int i = 0;
         i < 20;
         i++)
    {
        Serial.print(
            i
        );

        Serial.print(
            " "
        );

        Serial.println(
            mel_db[i],
            7
        );
    }
}


// ============================================================
// MFCC DEBUG
// ============================================================

void printMFCC()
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
         i < NUM_MFCC;
         i++)
    {
        Serial.print(
            "MFCC["
        );

        if (i < 10)
        {
            Serial.print(
                "0"
            );
        }

        Serial.print(
            i
        );

        Serial.print(
            "] = "
        );

        Serial.println(
            mfcc_features[0][i],
            8
        );
    }
}


// ============================================================
// COMPARISON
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

    float maximum =
        0.0f;

    float total =
        0.0f;

    for (int i = 0;
         i < NUM_MFCC;
         i++)
    {
        float py =
            python_mfcc[i];

        float esp =
            mfcc_features[0][i];

        float diff =
            fabsf(
                py - esp
            );

        if (diff >
            maximum)
        {
            maximum =
                diff;
        }

        total +=
            diff;

        Serial.print(
            i
        );

        Serial.print(
            " | Python = "
        );

        Serial.print(
            py,
            5
        );

        Serial.print(
            " | ESP32 = "
        );

        Serial.print(
            esp,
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

    float average =
        total /
        NUM_MFCC;

    Serial.println();

    Serial.print(
        "Maximum difference: "
    );

    Serial.println(
        maximum,
        6
    );

    Serial.print(
        "Average difference: "
    );

    Serial.println(
        average,
        6
    );

    Serial.println();

    if (maximum < 0.1f)
    {
        Serial.println(
            "RESULT: MFCC MATCH!"
        );
    }
    else if (maximum < 1.0f)
    {
        Serial.println(
            "RESULT: VERY CLOSE"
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
// MEMORY
// ============================================================

void printMemory()
{
    Serial.println();
    Serial.println(
        "=========================================="
    );

    Serial.println(
        "MEMORY"
    );

    Serial.println(
        "=========================================="
    );

    Serial.print(
        "Free heap: "
    );

    Serial.println(
        ESP.getFreeHeap()
    );

    if (psramFound())
    {
        Serial.print(
            "Free PSRAM: "
        );

        Serial.println(
            ESP.getFreePsram()
        );
    }
}


// ============================================================
// SETUP
// ============================================================

void setup()
{
    Serial.begin(
        115200
    );

    delay(
        2000
    );

    Serial.println();
    Serial.println(
        "=========================================="
    );

    Serial.println(
        "HEY ISRO - LIBROSA MFCC COMPARISON"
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


    // --------------------------------------------------------
    // PSRAM
    // --------------------------------------------------------

    if (psramFound())
    {
        Serial.println();
        Serial.println(
            "PSRAM detected."
        );

        Serial.print(
            "Free PSRAM: "
        );

        Serial.println(
            ESP.getFreePsram()
        );
    }


    // --------------------------------------------------------
    // Memory
    // --------------------------------------------------------

    printMemory();


    // --------------------------------------------------------
    // Hann
    // --------------------------------------------------------

    createHannWindow();


    // --------------------------------------------------------
    // Mel
    // --------------------------------------------------------

    Serial.println();
    Serial.println(
        "Using EXACT librosa Mel filterbank..."
    );

    Serial.print(
        "Mel filterbank elements: "
    );

    Serial.println(
        NUM_MELS *
        (FFT_HALF + 1)
    );

    Serial.print(
        "Mel filterbank size: "
    );

    Serial.print(
        NUM_MELS *
        (FFT_HALF + 1) *
        sizeof(float)
    );

    Serial.println(
        " bytes"
    );


    // --------------------------------------------------------
    // DCT
    // --------------------------------------------------------

    Serial.println();
    Serial.println(
        "Using EXACT DCT-II matrix..."
    );

    Serial.print(
        "DCT matrix elements: "
    );

    Serial.println(
        NUM_MFCC *
        NUM_MELS
    );

    Serial.print(
        "DCT matrix size: "
    );

    Serial.print(
        NUM_MFCC *
        NUM_MELS *
        sizeof(float)
    );

    Serial.println(
        " bytes"
    );


    // --------------------------------------------------------
    // MFCC
    // --------------------------------------------------------

    calculateAllMFCC();


    // --------------------------------------------------------
    // Results
    // --------------------------------------------------------

    printMelFrame0();

    printMFCC();

    compareMFCC();


    // --------------------------------------------------------
    // Memory
    // --------------------------------------------------------

    printMemory();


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
    delay(1000);
}