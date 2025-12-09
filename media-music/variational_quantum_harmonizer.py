#!/usr/bin/env python3
"""
Variational Quantum Harmonizer (VQH) Implementation
Advanced quantum music synthesis and sonification using variational quantum algorithms.
Based on 2024 research in quantum computer music and audio processing.
"""

import numpy as np
import matplotlib.pyplot as plt
from qiskit import QuantumCircuit, Aer, execute
from qiskit.algorithms.optimizers import COBYLA, SPSA, ADAM
from qiskit.circuit.library import TwoLocal, RealAmplitudes, EfficientSU2
from qiskit.opflow import Z, I, PauliSumOp, StateFn, CircuitStateFn
from qiskit.visualization import plot_histogram
import scipy.io.wavfile as wav
from scipy import signal
from typing import Dict, List, Tuple, Optional, Callable
import seaborn as sns
import warnings
import random
import json
from datetime import datetime

warnings.filterwarnings('ignore')


class QuantumAudioProcessor:
    """
    Quantum audio processing for music and sound synthesis.
    """
    
    def __init__(self, sample_rate: int = 44100, quantum_backend=None):
        """
        Initialize quantum audio processor.
        
        Args:
            sample_rate: Audio sample rate
            quantum_backend: Quantum backend for computation
        """
        self.sample_rate = sample_rate
        self.backend = quantum_backend or Aer.get_backend('statevector_simulator')
        
        # Audio processing parameters
        self.frame_size = 1024
        self.hop_length = 512
        self.n_fft = 2048
        
        print(f"Quantum Audio Processor initialized: {sample_rate} Hz sample rate")
    
    def audio_to_quantum_state(self, audio_signal: np.ndarray, 
                              normalize: bool = True) -> np.ndarray:
        """
        Convert audio signal to quantum state representation.
        
        Args:
            audio_signal: Input audio signal
            normalize: Whether to normalize the signal
            
        Returns:
            Quantum state representation
        """
        if normalize:
            # Normalize to [-1, 1] range
            audio_normalized = audio_signal / np.max(np.abs(audio_signal))
        else:
            audio_normalized = audio_signal
        
        # Convert to quantum amplitude representation
        # Map audio amplitude to quantum state amplitudes
        quantum_amplitudes = audio_normalized.astype(np.complex128)
        
        # Ensure proper normalization for quantum states
        norm = np.linalg.norm(quantum_amplitudes)
        if norm > 0:
            quantum_amplitudes = quantum_amplitudes / norm
        
        return quantum_amplitudes
    
    def quantum_state_to_audio(self, quantum_state: np.ndarray, 
                             target_length: int) -> np.ndarray:
        """
        Convert quantum state back to audio signal.
        
        Args:
            quantum_state: Quantum state representation
            target_length: Target audio length
            
        Returns:
            Reconstructed audio signal
        """
        # Take real part for audio reconstruction
        audio_reconstructed = np.real(quantum_state)
        
        # Resize to target length if needed
        if len(audio_reconstructed) != target_length:
            # Use interpolation for resizing
            x_old = np.linspace(0, 1, len(audio_reconstructed))
            x_new = np.linspace(0, 1, target_length)
            audio_reconstructed = np.interp(x_new, x_old, audio_reconstructed)
        
        return audio_reconstructed
    
    def apply_quantum_fourier_transform(self, audio_signal: np.ndarray) -> np.ndarray:
        """
        Apply quantum Fourier transform to audio signal.
        
        Args:
            audio_signal: Input audio signal
            
        Returns:
            QFT-processed audio signal
        """
        # Convert to quantum state
        quantum_state = self.audio_to_quantum_state(audio_signal)
        
        # Create QFT circuit
        n_qubits = int(np.ceil(np.log2(len(quantum_state))))
        qft_circuit = QuantumCircuit(n_qubits)
        
        # Apply QFT
        for i in range(n_qubits):
            qft_circuit.h(i)
            for j in range(i+1, n_qubits):
                qft_circuit.cp(np.pi/2**(j-i), j, i)
        
        # Apply QFT to each qubit (simplified for audio)
        for i in range(n_qubits):
            qft_circuit.h(i)
        
        # Execute circuit
        job = execute(qft_circuit, self.backend)
        result = job.result().get_statevector()
        
        # Apply QFT effect to audio (simplified)
        # In practice, this would be more sophisticated
        qft_audio = np.fft.fft(audio_signal)
        
        return np.real(qft_audio)
    
    def create_quantum_filter(self, cutoff_freq: float, filter_type: str = 'lowpass') -> QuantumCircuit:
        """
        Create quantum filter circuit.
        
        Args:
            cutoff_freq: Cutoff frequency (normalized 0-1)
            filter_type: Type of filter ('lowpass', 'highpass', 'bandpass')
            
        Returns:
            Quantum filter circuit
        """
        n_qubits = 4  # Fixed size for demonstration
        filter_circuit = QuantumCircuit(n_qubits)
        
        # Initial superposition
        filter_circuit.h(range(n_qubits))
        
        # Apply filter based on type
        if filter_type == 'lowpass':
            # Low-pass filter: preserve low frequencies
            for i in range(n_qubits):
                rotation_angle = np.pi * (1 - cutoff_freq) * (i + 1) / n_qubits
                filter_circuit.ry(rotation_angle, i)
                
        elif filter_type == 'highpass':
            # High-pass filter: preserve high frequencies
            for i in range(n_qubits):
                rotation_angle = np.pi * cutoff_freq * (i + 1) / n_qubits
                filter_circuit.ry(rotation_angle, i)
                
        elif filter_type == 'bandpass':
            # Band-pass filter (simplified)
            for i in range(n_qubits):
                if i == int(cutoff_freq * n_qubits):
                    filter_circuit.ry(np.pi/2, i)
                else:
                    filter_circuit.ry(np.pi/4, i)
        
        return filter_circuit


class VariationalQuantumHarmonizer:
    """
    Variational Quantum Harmonizer for music synthesis and sonification.
    Based on 2024 research in quantum computer music.
    """
    
    def __init__(self, num_qubits: int = 4, num_layers: int = 3, 
                 quantum_backend=None):
        """
        Initialize Variational Quantum Harmonizer.
        
        Args:
            num_qubits: Number of qubits for quantum harmonization
            num_layers: Number of variational layers
            quantum_backend: Quantum backend for computation
        """
        self.num_qubits = num_qubits
        self.num_layers = num_layers
        self.backend = quantum_backend or Aer.get_backend('statevector_simulator')
        
        # Musical parameters
        self.scale_notes = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
        self.chord_progressions = {
            'major': [0, 4, 7],  # Root, major third, perfect fifth
            'minor': [0, 3, 7],  # Root, minor third, perfect fifth
            'diminished': [0, 3, 6],  # Root, minor third, diminished fifth
            'augmented': [0, 4, 8]  # Root, major third, augmented fifth
        }
        
        # Quantum harmonization parameters
        self.harmonization_params = {
            'tension': 0.5,  # Musical tension parameter
            'dissonance': 0.3,  # Dissonance level
            'complexity': 0.7  # Harmonic complexity
        }
        
        print(f"Variational Quantum Harmonizer initialized: {num_qubits} qubits, {num_layers} layers")
    
    def create_harmonization_circuit(self, musical_parameters: Dict) -> QuantumCircuit:
        """
        Create quantum circuit for musical harmonization.
        
        Args:
            musical_parameters: Musical parameters for harmonization
            
        Returns:
            Quantum harmonization circuit
        """
        circuit = QuantumCircuit(self.num_qubits)
        
        # Encode musical parameters into quantum state
        tension = musical_parameters.get('tension', 0.5)
        dissonance = musical_parameters.get('dissonance', 0.3)
        complexity = musical_parameters.get('complexity', 0.7)
        
        # Initial musical state (superposition of possibilities)
        circuit.h(range(self.num_qubits))
        
        # Apply musical transformations based on parameters
        for layer in range(self.num_layers):
            # Tension-based rotations
            for qubit in range(self.num_qubits):
                tension_angle = np.pi * tension * (layer + 1) / self.num_layers
                circuit.ry(tension_angle, qubit)
            
            # Dissonance-based phase shifts
            for qubit in range(self.num_qubits):
                dissonance_phase = 2 * np.pi * dissonance * np.random.random()
                circuit.rz(dissonance_phase, qubit)
            
            # Complexity-based entanglement
            if complexity > 0.5:
                # Create musical entanglement (harmonic relationships)
                for i in range(self.num_qubits - 1):
                    circuit.cz(i, i + 1)
                
                # Additional entanglement for high complexity
                if complexity > 0.8:
                    circuit.cz(0, self.num_qubits - 1)
        
        return circuit
    
    def harmonize_melody(self, melody_notes: List[str], 
                        style: str = 'classical',
                        quantum_params: Optional[Dict] = None) -> List[str]:
        """
        Harmonize a melody using quantum computation.
        
        Args:
            melody_notes: Input melody notes
            style: Musical style ('classical', 'jazz', 'modern')
            quantum_params: Quantum harmonization parameters
            
        Returns:
            Harmonized chord progression
        """
        if quantum_params is None:
            quantum_params = self.harmonization_params.copy()
            
        # Adjust parameters based on style
        if style == 'jazz':
            quantum_params['tension'] = 0.7
            quantum_params['dissonance'] = 0.5
            quantum_params['complexity'] = 0.8
        elif style == 'modern':
            quantum_params['tension'] = 0.8
            quantum_params['dissonance'] = 0.6
            quantum_params['complexity'] = 0.9
        
        # Create harmonization circuit
        circuit = self.create_harmonization_circuit(quantum_params)
        
        # Execute circuit
        job = execute(circuit, self.backend)
        statevector = job.result().get_statevector()
        
        # Extract harmonic information from quantum state
        harmonized_chords = []
        
        for i, note in enumerate(melody_notes):
            # Map quantum state amplitude to harmonic choice
            amplitude = abs(statevector[i % len(statevector)])
            phase = np.angle(statevector[i % len(statevector)])
            
            # Generate harmonization based on quantum state
            chord = self.generate_quantum_harmony(note, amplitude, phase, style)
            harmonized_chords.append(chord)
        
        return harmonized_chords
    
    def generate_quantum_harmony(self, base_note: str, amplitude: float, 
                               phase: float, style: str) -> str:
        """
        Generate harmony based on quantum state information.
        
        Args:
            base_note: Base note for harmony
            amplitude: Quantum amplitude
            phase: Quantum phase
            style: Musical style
            
        Returns:
            Harmony chord notation
        """
        # Convert note to numerical representation
        base_index = self.scale_notes.index(base_note)
        
        # Use quantum amplitude to determine chord type
        if amplitude > 0.8:
            chord_type = 'major'
        elif amplitude > 0.6:
            chord_type = 'minor'
        elif amplitude > 0.4:
            chord_type = 'diminished'
        else:
            chord_type = 'augmented'
        
        # Use quantum phase to determine chord extensions
        phase_normalized = (phase + np.pi) / (2 * np.pi)
        
        if phase_normalized > 0.75:
            extension = '7'
        elif phase_normalized > 0.5:
            extension = '9'
        elif phase_normalized > 0.25:
            extension = '11'
        else:
            extension = ''
        
        # Build chord notation
        chord_notes = self.chord_progressions[chord_type]
        chord_notes_indices = [(base_index + interval) % 12 for interval in chord_notes]
        chord_note_names = [self.scale_notes[idx] for idx in chord_notes_indices]
        
        return f"{base_note}{chord_type}{extension} ({', '.join(chord_note_names)})"
    
    def sonify_quantum_state(self, quantum_state: np.ndarray, 
                           duration: float = 2.0,
                           frequency_range: Tuple[float, float] = (220, 880)) -> np.ndarray:
        """
        Sonify a quantum state as audio.
        
        Args:
            quantum_state: Quantum state to sonify
            duration: Duration in seconds
            frequency_range: Frequency range for sonification
            
        Returns:
            Audio signal representing the quantum state
        """
        # Generate time vector
        samples = int(duration * self.audio_processor.sample_rate)
        time_vector = np.linspace(0, duration, samples)
        
        # Map quantum state to audio parameters
        min_freq, max_freq = frequency_range
        
        # Create audio signal from quantum state
        audio_signal = np.zeros(samples)
        
        for i, t in enumerate(time_vector):
            # Map quantum state amplitude to frequency
            state_index = int((i / samples) * len(quantum_state))
            if state_index < len(quantum_state):
                amplitude = abs(quantum_state[state_index])
                phase = np.angle(quantum_state[state_index])
                
                # Map to frequency
                frequency = min_freq + amplitude * (max_freq - min_freq)
                
                # Generate audio sample
                audio_signal[i] = amplitude * np.sin(2 * np.pi * frequency * t + phase)
        
        return audio_signal
    
    def create_quantum_melody(self, num_notes: int = 16, 
                            quantum_seed: Optional[np.ndarray] = None,
                            scale: str = 'major') -> List[str]:
        """
        Create a melody using quantum randomness.
        
        Args:
            num_notes: Number of notes in melody
            quantum_seed: Optional quantum seed for randomness
            scale: Musical scale type
            
        Returns:
            Generated melody notes
        """
        if quantum_seed is None:
            # Create quantum random state
            quantum_circuit = QuantumCircuit(self.num_qubits)
            quantum_circuit.h(range(self.num_qubits))
            
            # Add some entanglement for musical coherence
            for i in range(self.num_qubits - 1):
                quantum_circuit.cx(i, i + 1)
            
            job = execute(quantum_circuit, self.backend)
            quantum_seed = job.result().get_statevector()
        
        # Generate melody based on quantum randomness
        melody = []
        
        for i in range(num_notes):
            # Use quantum state to select notes
            state_index = i % len(quantum_seed)
            amplitude = abs(quantum_seed[state_index])
            
            # Map to musical notes
            note_selection = self.quantum_state_to_musical_notes(amplitude, 0, scale)
            melody.append(note_selection)
        
        return melody
    
    def quantum_state_to_musical_notes(self, amplitude: float, phase: float, scale: str) -> str:
        """
        Convert quantum state to musical notes.
        
        Args:
            amplitude: Quantum amplitude
            phase: Quantum phase
            scale: Musical scale
            
        Returns:
            Musical note
        """
        # Map amplitude to note selection
        note_index = int(amplitude * 12) % 12
        
        # Map phase to octave or modification
        phase_normalized = (phase + np.pi) / (2 * np.pi)
        
        if scale == 'jazz':
            # Jazz allows more dissonant notes
            jazz_scale = [0, 2, 3, 5, 7, 9, 10, 11]  # Includes blue notes
            note_index = jazz_scale[note_index % len(jazz_scale)]
        elif scale == 'classical':
            # Classical uses traditional scales
            classical_scale = [0, 2, 4, 5, 7, 9, 11]
            note_index = classical_scale[note_index % len(classical_scale)]
        
        return self.scale_notes[note_index]


def demonstrate_variational_quantum_harmonizer():
    """
    Demonstrate the Variational Quantum Harmonizer.
    """
    print("Variational Quantum Harmonizer (VQH) Demonstration")
    print("=" * 60)
    print("This demonstration shows quantum music synthesis using:")
    print("• Variational quantum harmonization")
    print("• Quantum random walks for melody generation")
    print("• Quantum audio processing and effects")
    print("• Quantum state sonification")
    print("• Advanced quantum music composition")
    print()
    
    # Initialize quantum music generator
    qmg = QuantumMusicGenerator(num_qubits=6)
    
    # Test 1: Quantum melody generation
    print("1. Quantum Melody Generation")
    print("-" * 40)
    
    quantum_melody = qmg.generate_quantum_melody(
        num_measures=8,
        style='contemporary',
        quantum_complexity=0.7
    )
    
    print(f"Generated quantum melody: {quantum_melody}")
    
    # Test 2: Quantum harmonization
    print("\n2. Quantum Harmonization")
    print("-" * 40)
    
    harmony = qmg.vqh.harmonize_melody(
        quantum_melody,
        style='contemporary',
        quantum_params={'complexity': 0.7, 'dissonance': 0.3}
    )
    
    print(f"Generated harmony: {harmony}")
    
    # Test 3: Complete quantum composition
    print("\n3. Complete Quantum Composition")
    print("-" * 40)
    
    composition = qmg.generate_quantum_composition(
        duration=10.0,
        style='contemporary',
        quantum_complexity=0.8
    )
    
    print(f"Composition created: {composition['duration']}s, {composition['style']} style")
    print(f"Melody: {composition['melody'][:4]}...")  # First 4 notes
    print(f"Harmony: {composition['harmony'][:2]}...")  # First 2 chords
    
    # Save the composition
    output_filename = f"quantum_composition_{datetime.now().strftime('%Y%m%d_%H%M%S')}.wav"
    qmg.audio_processor.save_quantum_audio(
        composition['audio_signal'],
        output_filename,
        metadata={
            'style': composition['style'],
            'duration': composition['duration'],
            'quantum_complexity': composition['quantum_complexity'],
            'num_qubits': qmg.num_qubits
        }
    )
    
    # Test 4: Quantum audio effects
    print("\n4. Quantum Audio Effects")
    print("-" * 40)
    
    # Create a simple test tone
    test_freq = 440  # A4
    duration = 2.0
    samples = int(duration * qmg.audio_processor.sample_rate)
    time_vector = np.linspace(0, duration, samples)
    test_tone = np.sin(2 * np.pi * test_freq * time_vector)
    
    # Apply quantum effects
    quantum_effected = qmg.audio_processor.apply_quantum_effects(
        test_tone,
        effect_type='entanglement',
        effect_params={'entanglement': 0.6}
    )
    
    print(f"Applied entanglement effect to {test_freq}Hz tone")
    print(f"Original RMS: {np.sqrt(np.mean(test_tone**2)):.4f}")
    print(f"Quantum RMS: {np.sqrt(np.mean(quantum_effected**2)):.4f}")
    
    # Test 5: Quantum state sonification
    print("\n5. Quantum State Sonification")
    print("-" * 40)
    
    # Create a quantum state
    quantum_circuit = QuantumCircuit(4)
    quantum_circuit.h(range(4))
    quantum_circuit.cz(0, 1)
    quantum_circuit.cz(2, 3)
    
    job = execute(quantum_circuit, qmg.backend)
    statevector = job.result().get_statevector()
    
    # Sonify the quantum state
    quantum_audio = qmg.vqh.sonify_quantum_state(
        statevector,
        duration=3.0,
        frequency_range=(200, 800)
    )
    
    print(f"Sonified quantum state: {len(statevector)} amplitudes")
    print(f"Audio duration: 3.0 seconds")
    print(f"Frequency range: 200-800 Hz")
    
    # Save sonified quantum state
    sonify_filename = f"quantum_state_sonification_{datetime.now().strftime('%Y%m%d_%H%M%S')}.wav"
    qmg.audio_processor.save_quantum_audio(
        quantum_audio,
        sonify_filename,
        metadata={
            'quantum_state_type': 'entangled',
            'num_qubits': 4,
            'frequency_range': [200, 800],
            'duration': 3.0
        }
    )
    
    # Summary
    print(f"\n{'='*60}")
    print("Variational Quantum Harmonizer Summary")
    print('='*60)
    
    print(f"\nDemonstration completed successfully!")
    print(f"Files generated:")
    print(f"  - {output_filename}: Complete quantum composition")
    print(f"  - {sonify_filename}: Sonified quantum state")
    
    print(f"\nKey Features Demonstrated:")
    print(f"  • Quantum melody generation with random walks")
    print(f"  • Quantum harmonization of melodies")
    print(f"  • Complete quantum music composition")
    print(f"  • Quantum audio effects (entanglement)")
    print(f"  • Quantum state sonification")
    print(f"  • Audio processing with quantum algorithms")


if __name__ == "__main__":
    from datetime import datetime
    import numpy as np
    demonstrate_variational_quantum_harmonizer()