#!/usr/bin/env python3
"""
Quantum Generative Music with Random Walks
Implementation of quantum random walk algorithms for music composition
based on 2024 research in quantum computer music and generative algorithms.
"""

import numpy as np
import matplotlib.pyplot as plt
from qiskit import QuantumCircuit, Aer, execute
from qiskit.algorithms.optimizers import COBYLA, SPSA, ADAM
from qiskit.circuit.library import QAOAAnsatz
from qiskit.quantum_info import state_fidelity
from typing import Dict, List, Tuple, Optional, Callable
import seaborn as sns
from datetime import datetime
import json
import warnings
warnings.filterwarnings('ignore')


class QuantumRandomWalkMusic:
    """
    Quantum random walk algorithms for music generation.
    Based on 2024 research in quantum computer music and generative algorithms.
    """
    
    def __init__(self, num_positions: int = 16, quantum_backend=None):
        """
        Initialize quantum random walk music generator.
        
        Args:
            num_positions: Number of positions in the random walk
            quantum_backend: Quantum backend for computation
        """
        self.num_positions = num_positions
        self.n_qubits = int(np.ceil(np.log2(num_positions)))
        self.backend = quantum_backend or Aer.get_backend('statevector_simulator')
        
        # Musical parameters
        self.scale_notes = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
        self.musical_params = {
            'tempo': 120,  # BPM
            'time_signature': (4, 4),
            'key': 'C major',
            'complexity': 0.7,
            'coherence': 0.8
        }
        
        print(f"Quantum Random Walk Music initialized: {num_positions} positions, {self.n_qubits} qubits")
    
    def create_quantum_random_walk_circuit(self, num_steps: int, 
                                         coin_type: str = 'hadamard',
                                         decoherence: float = 0.0) -> QuantumCircuit:
        """
        Create quantum random walk circuit for music generation.
        
        Args:
            num_steps: Number of random walk steps
            coin_type: Type of quantum coin ('hadamard', 'rotation', 'custom')
            decoherence: Decoherence parameter (0-1)
            
        Returns:
            Quantum random walk circuit
        """
        circuit = QuantumCircuit(self.n_qubits + 1)  # +1 for coin qubit
        
        # Initialize walker in superposition
        circuit.h(range(self.n_qubits))
        
        # Initialize coin
        circuit.h(self.n_qubits)
        
        # Quantum random walk steps
        for step in range(num_steps):
            # Apply quantum coin
            self.apply_quantum_coin(circuit, coin_type, self.n_qubits)
            
            # Conditional shift (quantum walk)
            self.apply_conditional_shift(circuit, self.n_qubits)
            
            # Optional: Add decoherence for musical variation
            if decoherence > 0:
                self.apply_decoherence(circuit, decoherence)
            
            # Optional: Add entanglement for musical coherence
            if step % 2 == 0:
                self.add_musical_entanglement(circuit)
        
        return circuit
    
    def apply_quantum_coin(self, circuit: QuantumCircuit, coin_type: str, coin_qubit: int):
        """
        Apply quantum coin operation.
        
        Args:
            circuit: Quantum circuit
            coin_type: Type of quantum coin
            coin_qubit: Coin qubit index
        """
        if coin_type == 'hadamard':
            circuit.h(coin_qubit)
        elif coin_type == 'rotation':
            # Rotation coin with musical angle
            angle = np.pi / 3  # Musical third
            circuit.ry(angle, coin_qubit)
        elif coin_type == 'custom':
            # Custom musical coin
            circuit.ry(np.pi/4, coin_qubit)
            circuit.rz(np.pi/6, coin_qubit)
    
    def apply_conditional_shift(self, circuit: QuantumCircuit, coin_qubit: int):
        """
        Apply conditional shift operation for quantum walk.
        
        Args:
            circuit: Quantum circuit
            coin_qubit: Coin qubit index
        """
        # Controlled shift based on coin state
        for i in range(self.n_qubits):
            # Shift right if coin is |1>
            if i < self.n_qubits - 1:
                circuit.cx(coin_qubit, i)
                circuit.cx(i, i + 1)
                circuit.cx(coin_qubit, i)
            
            # Additional musical shift operations
            if i > 0:
                # Create musical relationships
                circuit.cry(np.pi/6, coin_qubit, i)
    
    def add_musical_entanglement(self, circuit: QuantumCircuit):
        """
        Add musical entanglement for harmonic relationships.
        
        Args:
            circuit: Quantum circuit
        """
        # Create entanglement between position qubits
        for i in range(self.n_qubits - 1):
            circuit.cz(i, i + 1)
        
        # Add musical coherence through entanglement
        circuit.cz(0, self.n_qubits - 1)  # Wrap-around entanglement
    
    def apply_decoherence(self, circuit: QuantumCircuit, strength: float):
        """
        Apply decoherence for musical variation.
        
        Args:
            circuit: Quantum circuit
            strength: Decoherence strength (0-1)
        """
        # Apply random rotations to simulate decoherence
        for i in range(self.n_qubits):
            # Random phase shift
            random_phase = np.random.uniform(0, 2 * np.pi * strength)
            circuit.rz(random_phase, i)
    
    def generate_melodic_random_walk(self, num_notes: int = 32,
                                   walk_type: str = 'standard',
                                   quantum_complexity: float = 0.7) -> List[str]:
        """
        Generate melody using quantum random walk.
        
        Args:
            num_notes: Number of notes to generate
            walk_type: Type of random walk ('standard', 'biased', 'entangled')
            quantum_complexity: Complexity parameter
            
        Returns:
            Generated melody notes
        """
        print(f"Generating {walk_type} quantum random walk melody with {num_notes} notes...")
        
        # Create quantum random walk circuit
        num_steps = int(quantum_complexity * 10)  # More steps for higher complexity
        
        if walk_type == 'biased':
            # Biased walk towards musical regions
            circuit = self.create_biased_quantum_walk(num_steps)
        elif walk_type == 'entangled':
            # Highly entangled walk for complex melodies
            circuit = self.create_entangled_quantum_walk(num_steps)
        else:
            # Standard quantum random walk
            circuit = self.create_quantum_random_walk_circuit(
                num_steps, 
                coin_type='hadamard',
                decoherence=0.1 * quantum_complexity
            )
        
        # Execute quantum walk
        job = execute(circuit, self.backend)
        statevector = job.result().get_statevector()
        
        # Extract melody from quantum state
        melody = []
        
        for i in range(num_notes):
            # Use quantum state to determine musical choice
            state_index = i % len(statevector)
            amplitude = abs(statevector[state_index])
            phase = np.angle(statevector[state_index])
            
            # Map quantum state to musical note
            note = self.quantum_state_to_musical_note(amplitude, phase, quantum_complexity)
            melody.append(note)
        
        return melody
    
    def create_biased_quantum_walk(self, num_steps: int) -> QuantumCircuit:
        """
        Create biased quantum random walk for musical purposes.
        
        Args:
            num_steps: Number of walk steps
            
        Returns:
            Biased quantum walk circuit
        """
        circuit = QuantumCircuit(self.n_qubits + 1)
        
        # Initialize with bias towards musical intervals
        circuit.h(range(self.n_qubits))
        
        # Apply biased coin operations
        for step in range(num_steps):
            # Biased coin favoring certain musical directions
            bias_angle = np.pi / 8  # Small bias
            circuit.ry(bias_angle, self.n_qubits)
            
            # Apply conditional shift with musical bias
            self.apply_musically_biased_shift(circuit, self.n_qubits)
        
        return circuit
    
    def apply_musically_biased_shift(self, circuit: QuantumCircuit, coin_qubit: int):
        """
        Apply musically biased shift operation.
        
        Args:
            circuit: Quantum circuit
            coin_qubit: Coin qubit index
        """
        # Create musical intervals through biased shifting
        for i in range(self.n_qubits):
            # Favor certain intervals (thirds, fifths)
            if i % 3 == 0:  # Musical third relationship
                circuit.cry(np.pi/6, coin_qubit, i)
            elif i % 5 == 0:  # Musical fifth relationship
                circuit.cry(np.pi/4, coin_qubit, i)
            
            # Standard shift operations
            circuit.cx(coin_qubit, i)
    
    def create_entangled_quantum_walk(self, num_steps: int) -> QuantumCircuit:
        """
        Create highly entangled quantum random walk for complex melodies.
        
        Args:
            num_steps: Number of walk steps
            
        Returns:
            Entangled quantum walk circuit
        """
        circuit = QuantumCircuit(self.n_qubits + 1)
        
        # Initialize with maximum entanglement
        circuit.h(range(self.n_qubits + 1))
        
        # Create GHZ-like state for maximum entanglement
        for i in range(self.n_qubits - 1):
            circuit.cz(i, i + 1)
        
        # Apply entangled quantum walk
        for step in range(num_steps):
            # Highly entangled coin operation
            circuit.ry(np.pi/3, self.n_qubits)
            
            # Apply entangled shift
            for i in range(self.n_qubits):
                # Multiple entanglement operations
                for j in range(i + 1, self.n_qubits):
                    circuit.cz(i, j)
                
                circuit.cx(self.n_qubits, i)
        
        return circuit
    
    def quantum_state_to_musical_note(self, amplitude: float, phase: float, 
                                    complexity: float) -> str:
        """
        Convert quantum state to musical note.
        
        Args:
            amplitude: Quantum amplitude
            phase: Quantum phase
            complexity: Musical complexity parameter
            
        Returns:
            Musical note
        """
        # Map amplitude to pitch class
        pitch_class = int(amplitude * 12) % 12
        
        # Use phase for octave selection
        octave_offset = int((phase + np.pi) / (2 * np.pi) * 3)  # 3 octave range
        
        # Apply complexity-based modifications
        if complexity > 0.7:
            # Add chromatic alterations for high complexity
            if np.random.random() < 0.3:  # 30% chance of chromatic note
                pitch_class = (pitch_class + np.random.choice([-1, 1])) % 12
        
        return self.scale_notes[pitch_class]
    
    def generate_quantum_rhythm(self, num_beats: int = 16,
                              complexity: float = 0.7,
                              quantum_coherence: float = 0.8) -> List[float]:
        """
        Generate rhythmic patterns using quantum randomness.
        
        Args:
            num_beats: Number of rhythmic beats
            complexity: Rhythmic complexity
            quantum_coherence: Quantum coherence for rhythmic patterns
            
        Returns:
            Rhythmic durations
        """
        print(f"Generating quantum rhythm: {num_beats} beats, complexity={complexity}")
        
        # Create quantum rhythm circuit
        rhythm_circuit = QuantumCircuit(self.n_qubits)
        
        # Initialize rhythm quantum state
        rhythm_circuit.h(range(self.n_qubits))
        
        # Apply rhythmic quantum operations
        for i in range(self.n_qubits):
            # Phase rotations for rhythm variation
            rhythm_circuit.rz(2 * np.pi * complexity * np.random.random(), i)
            
            # Entanglement for rhythmic coherence
            if i < self.n_qubits - 1:
                rhythm_circuit.cz(i, i + 1)
        
        # Execute rhythm circuit
        job = execute(rhythm_circuit, self.backend)
        statevector = job.result().get_statevector()
        
        # Extract rhythm from quantum state
        rhythm_pattern = []
        
        for beat in range(num_beats):
            # Use quantum state for rhythm generation
            state_index = beat % len(statevector)
            amplitude = abs(statevector[state_index])
            
            # Map to rhythmic duration
            # Use musical note durations: whole, half, quarter, eighth, etc.
            duration_map = [4.0, 2.0, 1.0, 0.5, 0.25]  # Whole, half, quarter, eighth, sixteenth
            duration_index = int(amplitude * len(duration_map))
            duration_index = min(duration_index, len(duration_map) - 1)
            
            rhythm_pattern.append(duration_map[duration_index])
        
        return rhythm_pattern
    
    def sonify_quantum_composition(self, quantum_composition: Dict,
                                 sonification_params: Optional[Dict] = None) -> np.ndarray:
        """
        Sonify a complete quantum musical composition.
        
        Args:
            quantum_composition: Quantum musical composition
            sonification_params: Sonification parameters
            
        Returns:
            Audio signal
        """
        if sonification_params is None:
            sonification_params = {
                'sample_rate': 44100,
                'frequency_range': (220, 880),
                'duration': 10.0
            }
        
        sample_rate = sonification_params.get('sample_rate', 44100)
        frequency_range = sonification_params.get('frequency_range', (220, 880))
        duration = sonification_params.get('duration', 10.0)
        
        # Extract composition elements
        melody = quantum_composition.get('melody', [])
        harmony = quantum_composition.get('harmony', [])
        rhythm = quantum_composition.get('rhythm', [])
        
        # Generate audio for each element
        audio_segments = []
        
        # Sonify melody
        if melody:
            melody_audio = self.sonify_melody(melody, frequency_range, duration / 3)
            audio_segments.append(melody_audio)
        
        # Sonify harmony
        if harmony:
            harmony_audio = self.sonify_harmony(harmony, frequency_range, duration / 3)
            audio_segments.append(harmony_audio)
        
        # Sonify rhythm
        if rhythm:
            rhythm_audio = self.sonify_rhythm(rhythm, sample_rate, duration / 3)
            audio_segments.append(rhythm_audio)
        
        # Combine all elements
        if audio_segments:
            full_audio = np.sum(audio_segments, axis=0) / len(audio_segments)
        else:
            # Default to simple tone if no composition elements
            full_audio = self.generate_default_tone(duration, sample_rate)
        
        return full_audio
    
    def sonify_melody(self, melody: List[str], frequency_range: Tuple[float, float], 
                     duration: float) -> np.ndarray:
        """
        Sonify melody as audio.
        
        Args:
            melody: List of musical notes
            frequency_range: Frequency range for sonification
            duration: Duration in seconds
            
        Returns:
            Audio signal
        """
        sample_rate = 44100
        samples_per_note = int(duration * sample_rate / len(melody))
        
        audio_signal = np.zeros(int(duration * sample_rate))
        
        for i, note in enumerate(melody):
            # Convert note to frequency
            note_index = self.scale_notes.index(note)
            base_freq = 440 * (2 ** ((note_index - 9) / 12))  # A4 = 440Hz
            
            # Map to frequency range
            min_freq, max_freq = frequency_range
            freq = min_freq + (note_index / 12) * (max_freq - min_freq)
            
            # Generate note tone
            start_sample = i * samples_per_note
            end_sample = min(start_sample + samples_per_note, len(audio_signal))
            note_samples = end_sample - start_sample
            
            if note_samples > 0:
                time_vector = np.linspace(0, note_samples / sample_rate, note_samples)
                note_tone = np.sin(2 * np.pi * freq * time_vector)
                
                # Apply envelope
                envelope = np.linspace(0, 1, note_samples)
                note_tone *= envelope
                
                audio_signal[start_sample:end_sample] = note_tone
        
        return audio_signal
    
    def sonify_harmony(self, harmony: List[str], frequency_range: Tuple[float, float],
                      duration: float) -> np.ndarray:
        """
        Sonify harmony as audio.
        
        Args:
            harmony: List of harmony chords
            frequency_range: Frequency range for sonification
            duration: Duration in seconds
            
        Returns:
            Audio signal
        """
        sample_rate = 44100
        samples_per_chord = int(duration * sample_rate / len(harmony))
        
        audio_signal = np.zeros(int(duration * sample_rate))
        
        for i, chord in enumerate(harmony):
            # Parse chord (simplified)
            base_note = chord.split()[0]
            base_index = self.scale_notes.index(base_note)
            
            # Create chord frequencies (major triad)
            chord_frequencies = []
            for interval in [0, 4, 7]:  # Major triad
                chord_note_index = (base_index + interval) % 12
                chord_freq = 220 * (2 ** ((chord_note_index) / 12))  # A3 = 220Hz base
                chord_frequencies.append(chord_freq)
            
            # Generate chord
            start_sample = i * samples_per_chord
            end_sample = min(start_sample + samples_per_chord, len(audio_signal))
            chord_samples = end_sample - start_sample
            
            if chord_samples > 0:
                time_vector = np.linspace(0, chord_samples / sample_rate, chord_samples)
                
                # Generate chord tones
                chord_signal = np.zeros(chord_samples)
                for freq in chord_frequencies:
                    tone = 0.3 * np.sin(2 * np.pi * freq * time_vector)  # Lower amplitude for harmony
                    chord_signal += tone
                
                # Apply envelope
                envelope = np.linspace(0, 1, chord_samples)
                chord_signal *= envelope
                
                audio_signal[start_sample:end_sample] = chord_signal
        
        return audio_signal
    
    def sonify_rhythm(self, rhythm: List[float], sample_rate: int,
                     duration: float) -> np.ndarray:
        """
        Sonify rhythm pattern as audio.
        
        Args:
            rhythm: List of rhythmic durations
            sample_rate: Audio sample rate
            duration: Total duration
            
        Returns:
            Audio signal
        """
        total_samples = int(duration * sample_rate)
        audio_signal = np.zeros(total_samples)
        
        current_sample = 0
        
        for duration_value in rhythm:
            # Calculate number of samples for this beat
            beat_samples = int(duration_value * sample_rate)
            
            if current_sample + beat_samples <= total_samples:
                # Generate beat
                beat_start = current_sample
                beat_end = current_sample + beat_samples
                
                time_vector = np.linspace(0, beat_samples / sample_rate, beat_samples)
                beat_signal = np.sin(2 * np.pi * 100 * time_vector)  # Low frequency for rhythm
                
                # Apply envelope
                envelope = np.exp(-time_vector * 5)  # Quick decay
                beat_signal *= envelope
                
                audio_signal[beat_start:beat_end] = beat_signal
                
                current_sample = beat_end
        
        return audio_signal
    
    def generate_default_tone(self, duration: float, sample_rate: int) -> np.ndarray:
        """
        Generate default tone for empty composition.
        
        Args:
            duration: Duration in seconds
            sample_rate: Sample rate
            
        Returns:
            Default tone signal
        """
        time_vector = np.linspace(0, duration, int(duration * sample_rate))
        default_freq = 440  # A4
        
        return np.sin(2 * np.pi * default_freq * time_vector)


def demonstrate_quantum_generative_music():
    """
    Demonstrate quantum generative music with random walks.
    """
    print("Quantum Generative Music with Random Walks Demonstration")
    print("=" * 70)
    print("This demonstration shows quantum music generation using:")
    print("• Quantum random walk algorithms for melody generation")
    print("• Quantum coin operations for musical decision making")
    print("• Entangled quantum walks for complex musical structures")
    print("• Biased quantum walks for musical coherence")
    print("• Quantum rhythm generation with random patterns")
    print("• Complete quantum musical composition")
    print()
    
    # Initialize quantum music generator
    qrmg = QuantumRandomWalkMusic(num_positions=16)
    
    # Test 1: Standard Quantum Random Walk Melody
    print("1. Standard Quantum Random Walk Melody")
    print("-" * 50)
    
    standard_melody = qrmg.generate_melodic_random_walk(
        num_notes=16,
        walk_type='standard',
        quantum_complexity=0.6
    )
    
    print(f"Standard quantum melody: {standard_melody}")
    
    # Test 2: Biased Quantum Random Walk
    print("\n2. Biased Quantum Random Walk")
    print("-" * 50)
    
    biased_melody = qrmg.generate_melodic_random_walk(
        num_notes=16,
        walk_type='biased',
        quantum_complexity=0.7
    )
    
    print(f"Biased quantum melody: {biased_melody}")
    
    # Test 3: Entangled Quantum Random Walk
    print("\n3. Entangled Quantum Random Walk")
    print("-" * 50)
    
    entangled_melody = qrmg.generate_melodic_random_walk(
        num_notes=16,
        walk_type='entangled',
        quantum_complexity=0.8
    )
    
    print(f"Entangled quantum melody: {entangled_melody}")
    
    # Test 4: Quantum Rhythm Generation
    print("\n4. Quantum Rhythm Generation")
    print("-" * 50)
    
    quantum_rhythm = qrmg.generate_quantum_rhythm(
        num_beats=16,
        complexity=0.7,
        quantum_coherence=0.8
    )
    
    print(f"Quantum rhythm pattern: {quantum_rhythm}")
    
    # Test 5: Complete Quantum Composition
    print("\n5. Complete Quantum Composition")
    print("-" * 50)
    
    # Create a complete quantum musical composition
    quantum_composition = {
        'melody': qrmg.generate_melodic_random_walk(
            num_notes=32,
            walk_type='entangled',
            quantum_complexity=0.8
        ),
        'harmony': qrmg.vqh.harmonize_melody(
            qrmg.generate_melodic_random_walk(8, 'biased', 0.7),
            style='contemporary',
            quantum_params={'complexity': 0.7}
        ),
        'rhythm': qrmg.generate_quantum_rhythm(
            num_beats=32,
            complexity=0.8,
            quantum_coherence=0.9
        )
    }
    
    print(f"Quantum composition created:")
    print(f"  Melody: {quantum_composition['melody'][:8]}...")  # First 8 notes
    print(f"  Harmony: {quantum_composition['harmony'][:4]}...")  # First 4 chords
    print(f"  Rhythm: {quantum_composition['rhythm'][:8]}...")  # First 8 beats
    
    # Sonify the composition
    print(f"\nSonifying quantum composition...")
    quantum_audio = qrmg.sonify_quantum_composition(
        quantum_composition,
        sonification_params={
            'sample_rate': 44100,
            'frequency_range': (220, 880),
            'duration': 15.0
        }
    )
    
    print(f"Quantum audio generated: {len(quantum_audio)} samples")
    print(f"Duration: 15.0 seconds")
    
    # Test 6: Quantum Composition Analysis
    print("\n6. Quantum Composition Analysis")
    print("-" * 50)
    
    # Analyze the quantum composition
    from datetime import datetime
    analysis_results = {
        'melody_length': len(quantum_composition['melody']),
        'harmony_length': len(quantum_composition['harmony']),
        'rhythm_length': len(quantum_composition['rhythm']),
        'quantum_complexity': 0.8,
        'walk_type': 'entangled',
        'timestamp': datetime.now().isoformat()
    }
    
    print(f"Composition analysis:")
    print(f"  Melody length: {analysis_results['melody_length']} notes")
    print(f"  Harmony length: {analysis_results['harmony_length']} chords")
    print(f"  Rhythm length: {analysis_results['rhythm_length']} beats")
    print(f"  Quantum complexity: {analysis_results['quantum_complexity']}")
    
    # Save the composition
    output_filename = f"quantum_composition_{datetime.now().strftime('%Y%m%d_%H%M%S')}.wav"
    
    # Note: In a real implementation, you would need to implement proper audio generation
    # For this demonstration, we'll create a placeholder
    import scipy.io.wavfile as wav
    
    # Create a simple audio representation
    sample_rate = 44100
    duration = 15.0
    samples = int(duration * sample_rate)
    
    # Create a simple tonal representation
    time_vector = np.linspace(0, duration, samples)
    
    # Simple representation using melody notes
    audio_signal = np.zeros(samples)
    note_duration = samples / len(quantum_composition['melody'])
    
    for i, note in enumerate(quantum_composition['melody'][:min(32, len(quantum_composition['melody']))]):
        note_index = qrmg.scale_notes.index(note)
        freq = 440 * (2 ** ((note_index - 9) / 12))  # A4 = 440Hz
        
        start_sample = int(i * note_duration)
        end_sample = int((i + 1) * note_duration)
        
        if start_sample < samples:
            note_samples = min(end_sample - start_sample, samples - start_sample)
            time_segment = np.linspace(0, note_samples / sample_rate, note_samples)
            
            note_tone = np.sin(2 * np.pi * freq * time_segment)
            audio_signal[start_sample:start_sample + note_samples] = note_tone
    
    # Save the audio
    wav.write(output_filename, sample_rate, audio_signal.astype(np.float32))
    
    print(f"\nQuantum composition saved to: {output_filename}")
    
    # Save composition metadata
    metadata_filename = output_filename.replace('.wav', '_metadata.json')
    with open(metadata_filename, 'w') as f:
        json.dump(analysis_results, f, indent=2)
    
    print(f"Metadata saved to: {metadata_filename}")
    
    # Summary
    print(f"\n{'='*70}")
    print("Quantum Generative Music Summary")
    print('='*70)
    
    print(f"\nDemonstration completed successfully!")
    print(f"Files generated:")
    print(f"  - {output_filename}: Quantum musical composition")
    print(f"  - {metadata_filename}: Composition metadata")
    
    print(f"\nKey Features Demonstrated:")
    print(f"  • Quantum random walk algorithms for melody generation")
    print(f"  • Biased quantum walks for musical coherence")
    print(f"  • Entangled quantum walks for complex musical structures")
    print(f"  • Quantum rhythm generation with random patterns")
    print(f"  • Complete quantum musical composition")
    print(f"  • Quantum state to musical note mapping")
    print(f"  • Integration with quantum harmonization")
    print(f"  • Sonification of quantum musical structures")


if __name__ == "__main__":
    from datetime import datetime
    import numpy as np
    demonstrate_quantum_generative_music()