import os
import pytest
import numpy as np

def test_tflite_model_structure():
    model_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        "firmware",
        "model",
        "hey_isro_int8.tflite"
    )
    
    if not os.path.exists(model_path):
        pytest.skip(f"Model file not found at {model_path}")
        
    try:
        import tensorflow as tf
        interpreter = tf.lite.Interpreter(model_path=model_path)
        interpreter.allocate_tensors()
        
        input_details = interpreter.get_input_details()
        output_details = interpreter.get_output_details()
        
        assert len(input_details) == 1
        assert len(output_details) == 1
        
        # Verify shape (1, 101, 20, 1)
        assert list(input_details[0]["shape"]) == [1, 101, 20, 1]
        
        # Verify INT8 quantization
        assert input_details[0]["dtype"] == np.int8
        assert output_details[0]["dtype"] == np.int8
    except ImportError:
        pytest.skip("TensorFlow not installed.")
