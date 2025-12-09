#!/usr/bin/env python3
"""
Basic functionality tests for quantum media and music processing applications.
Tests core functionalities without external dependencies.
"""

import unittest
import numpy as np
from qiskit import Aer, execute
from qiskit.circuit.library import QFT
import warnings
import os
import sys

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from variational_quantum_harmonizer import VQHarmonizer
from quantum_audio_qft import QuantumSTFT
from quantum_generative_music import QuantumRandomWalkComposer
from quantum_audio_watermarking import QuantumAudioWatermark

warnings.filterwarnings('ignore')


class TestBasicFunctionality(unittest.TestCase):
    """Basic functionality test suite."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.backend = Aer.get_backend('statevector_simulator')
        self.test_audio = np.random.randn(512)  # Test audio signal
    
    def test_variational_quantum_harmonizer(self):
        """Test Variational Quantum Harmonizer basic functionality."""
        print("Testing Variational Quantum Harmonizer...")
        
        # Create harmonizer
        harmonizer = VQHarmonizer(n_qubits=4, n_notes=8)
        
        # Test initialization
        self.assertEqual(harmonizer.n_qubits, 4)
        self.assertEqual(harmonizer.n_notes, 8)
        
        # Test variational circuit creation
        parameters = np.random.uniform(0, 2*np.pi, 10)
        circuit = harmonizer.create_variational_circuit(parameters)
        
        self.assertIsNotNone(circuit)
        self.assertEqual(circuit.num_qubits, 4)
        
        print("✓ Variational Quantum Harmonizer basic tests passed")
    
    def test_quantum_audio_qft(self):
        """Test Quantum Audio QFT basic functionality."""
        print("Testing Quantum Audio QFT...")
        
        # Create quantum STFT processor
        qstft = QuantumSTFT(window_size=256, hop_size=128, n_qubits=6)
        
        # Test initialization
        self.assertEqual(qstft.window_size, 256)
        self.assertEqual(qstft.hop_size, 128)
        self.assertEqual(qstft.n_qubits, 6)
        
        # Test audio to quantum state conversion
        quantum_state = qstft._audio_to_quantum_state(self.test_audio[:256])
        self.assertIsNotNone(quantum_state)
        
        print("✓ Quantum Audio QFT basic tests passed")
    
    def test_quantum_generative_music(self):
        """Test Quantum Generative Music basic functionality."""
        print("Testing Quantum Generative Music...")
        
        # Create quantum composer
        composer = QuantumRandomWalkComposer(n_qubits=3, walk_steps=6)
        
        # Test initialization
        self.assertEqual(composer.n_qubits, 3)
        self.assertEqual(composer.walk_steps, 6)
        self.assertEqual(len(composer.scale_notes), 7)
        
        # Test quantum random walk
        walk_circuit = composer.quantum_random_walk()
        self.assertIsNotNone(walk_circuit)
        self.assertEqual(walk_circuit.num_qubits, 3)
        
        # Test composition generation
        composition = composer.compose_quantum_music()
        self.assertIsNotNone(composition)
        self.assertIn('melody', composition)
        
        print("✓ Quantum Generative Music basic tests passed")
    
    def test_quantum_audio_watermarking(self):
        """Test Quantum Audio Watermarking basic functionality."""
        print("Testing Quantum Audio Watermarking...")
        
        # Create watermark system
        watermark = QuantumAudioWatermark(n_qubits=8, watermark_size=32)
        
        # Test initialization
        self.assertEqual(watermark.n_qubits, 8)
        self.assertEqual(watermark.watermark_size, 32)
        
        # Test audio to quantum conversion
        quantum_audio = watermark._audio_to_quantum(self.test_audio)
        self.assertIsNotNone(quantum_audio)
        
        print("✓ Quantum Audio Watermarking basic tests passed")
    
    def test_quantum_properties(self):
        """Test basic quantum properties."""
        print("Testing Quantum Properties...")
        
        # Test superposition
        from qiskit import QuantumCircuit
        circuit = QuantumCircuit(1)
        circuit.h(0)
        
        job = execute(circuit, self.backend)
        statevector = job.result().get_statevector()
        
        # Should be in superposition (equal amplitudes)
        self.assertAlmostEqual(abs(statevector[0]), abs(statevector[1]), places=5)
        
        # Test entanglement
        circuit2 = QuantumCircuit(2)
        circuit2.h(0)
        circuit2.cx(0, 1)
        
        job2 = execute(circuit2, self.backend)
        statevector2 = job2.result().get_statevector()
        
        # Should be in Bell state (entangled)
        bell_00 = abs(statevector2[0])
        bell_11 = abs(statevector2[3])
        self.assertTrue(bell_00 > 0.5 and bell_11 > 0.5)
        
        print("✓ Quantum properties tests passed")


def run_basic_tests():
    """Run basic functionality tests."""
    print("Quantum Media and Music Processing - Basic Functionality Tests")
    print("=" * 70)
    print("Testing core quantum media and music functionalities...")
    print()
    
    # Create test suite
    test_suite = unittest.TestSuite()
    test_loader = unittest.TestLoader()
    
    # Add basic tests
    basic_tests = test_loader.loadTestsFromTestCase(TestBasicFunctionality)
    test_suite.addTests(basic_tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Summary
    print(f"\n{'='*70}")
    print("Basic Tests Summary")
    print('='*70)
    
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Success rate: {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100):.1f}%")
    
    if result.wasSuccessful():
        print("\n✓ All basic functionality tests passed!")
        print("The quantum media and music processing implementations are working correctly.")
    else:
        print("\n⚠ Some tests failed. Please check the implementation.")
    
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_basic_tests()
    exit(0 if success else 1)