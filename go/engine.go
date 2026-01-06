package main

import (
	"encoding/json"
	"fmt"
	"math"
	"runtime"
	"sync"
)

// Entity représente une entité dans le système
type Entity struct {
	State    []float64
	Velocity []float64
	Frozen   bool
}

// System représente le système complet d'entités
type System struct {
	Entities []*Entity
	Size     int
	Dims     int
	mu       sync.RWMutex
}

// NewSystem crée un nouveau système
func NewSystem(size, dims int) *System {
	entities := make([]*Entity, size)
	for i := 0; i < size; i++ {
		entities[i] = &Entity{
			State:    make([]float64, dims),
			Velocity: make([]float64, dims),
			Frozen:   false,
		}
	}
	return &System{
		Entities: entities,
		Size:     size,
		Dims:     dims,
	}
}

// GetActiveIndices retourne indices des entités actives
func (s *System) GetActiveIndices() []int {
	s.mu.RLock()
	defer s.mu.RUnlock()
	
	active := []int{}
	for i, e := range s.Entities {
		if !e.Frozen {
			active = append(active, i)
		}
	}
	return active
}

// KineticEnergy calcule l'énergie cinétique totale
func (s *System) KineticEnergy() float64 {
	s.mu.RLock()
	defer s.mu.RUnlock()
	
	energy := 0.0
	for _, e := range s.Entities {
		if !e.Frozen {
			for _, v := range e.Velocity {
				energy += 0.5 * v * v
			}
		}
	}
	return energy
}

// Law interface pour lois physiques
type Law interface {
	ComputeForce(system *System, index int) []float64
	Type() string
}

// AttractionLaw - Loi d'attraction
type AttractionLaw struct {
	Target   []float64
	Strength float64
}

func (l *AttractionLaw) Type() string { return "Attraction" }

func (l *AttractionLaw) ComputeForce(system *System, index int) []float64 {
	entity := system.Entities[index]
	if entity.Frozen {
		return make([]float64, system.Dims)
	}
	
	// Déterminer cible
	target := l.Target
	if target == nil {
		// Centre de masse des entités actives
		target = make([]float64, system.Dims)
		count := 0
		for _, e := range system.Entities {
			if !e.Frozen {
				for d := 0; d < system.Dims; d++ {
					target[d] += e.State[d]
				}
				count++
			}
		}
		if count > 0 {
			for d := 0; d < system.Dims; d++ {
				target[d] /= float64(count)
			}
		}
	}
	
	// Force = strength * (target - position)
	force := make([]float64, system.Dims)
	for d := 0; d < system.Dims; d++ {
		force[d] = l.Strength * (target[d] - entity.State[d])
	}
	
	return force
}

// RepulsionLaw - Loi de répulsion
type RepulsionLaw struct {
	Strength float64
	Radius   float64
}

func (l *RepulsionLaw) Type() string { return "Repulsion" }

func (l *RepulsionLaw) ComputeForce(system *System, index int) []float64 {
	entity := system.Entities[index]
	if entity.Frozen {
		return make([]float64, system.Dims)
	}
	
	force := make([]float64, system.Dims)
	
	// Répulsion pairwise
	for j, other := range system.Entities {
		if j == index || other.Frozen {
			continue
		}
		
		// Vecteur et distance
		diff := make([]float64, system.Dims)
		distSq := 0.0
		for d := 0; d < system.Dims; d++ {
			diff[d] = entity.State[d] - other.State[d]
			distSq += diff[d] * diff[d]
		}
		
		if distSq < 1e-10 {
			continue
		}
		
		dist := math.Sqrt(distSq)
		
		// Force exponentielle
		magnitude := l.Strength * math.Exp(-dist/l.Radius)
		
		// Direction normalisée
		for d := 0; d < system.Dims; d++ {
			force[d] += magnitude * diff[d] / dist
		}
	}
	
	return force
}

// CoolingLaw - Loi de refroidissement
type CoolingLaw struct {
	Damping float64
}

func (l *CoolingLaw) Type() string { return "Cooling" }

func (l *CoolingLaw) ComputeForce(system *System, index int) []float64 {
	entity := system.Entities[index]
	if entity.Frozen {
		return make([]float64, system.Dims)
	}
	
	// Force = -damping * velocity
	force := make([]float64, system.Dims)
	for d := 0; d < system.Dims; d++ {
		force[d] = -l.Damping * entity.Velocity[d]
	}
	
	return force
}

// AlignmentLaw - Loi d'alignement
type AlignmentLaw struct {
	Strength float64
	Radius   float64
}

func (l *AlignmentLaw) Type() string { return "Alignment" }

func (l *AlignmentLaw) ComputeForce(system *System, index int) []float64 {
	entity := system.Entities[index]
	if entity.Frozen {
		return make([]float64, system.Dims)
	}
	
	// Calculer vélocité moyenne
	meanVel := make([]float64, system.Dims)
	count := 0
	
	if l.Radius <= 0 {
		// Alignement global
		for _, e := range system.Entities {
			if !e.Frozen {
				for d := 0; d < system.Dims; d++ {
					meanVel[d] += e.Velocity[d]
				}
				count++
			}
		}
	} else {
		// Alignement local
		for j, e := range system.Entities {
			if j == index || e.Frozen {
				continue
			}
			
			// Distance
			distSq := 0.0
			for d := 0; d < system.Dims; d++ {
				diff := entity.State[d] - e.State[d]
				distSq += diff * diff
			}
			
			if distSq <= l.Radius*l.Radius {
				for d := 0; d < system.Dims; d++ {
					meanVel[d] += e.Velocity[d]
				}
				count++
			}
		}
	}
	
	if count > 0 {
		for d := 0; d < system.Dims; d++ {
			meanVel[d] /= float64(count)
		}
	}
	
	// Force = strength * (mean_velocity - velocity)
	force := make([]float64, system.Dims)
	for d := 0; d < system.Dims; d++ {
		force[d] = l.Strength * (meanVel[d] - entity.Velocity[d])
	}
	
	return force
}

// Executor gère l'évolution parallèle
type Executor struct {
	System    *System
	Laws      []Law
	NWorkers  int
	History   *History
}

type History struct {
	Energy       []float64
	FrozenCount  []int
	ActiveCount  []int
}

// NewExecutor crée un executor
func NewExecutor(system *System, laws []Law) *Executor {
	return &Executor{
		System:   system,
		Laws:     laws,
		NWorkers: runtime.NumCPU(),
		History: &History{
			Energy:      []float64{},
			FrozenCount: []int{},
			ActiveCount: []int{},
		},
	}
}

// ComputeForcesParallel calcule forces en parallèle
func (e *Executor) ComputeForcesParallel() [][]float64 {
	forces := make([][]float64, e.System.Size)
	for i := range forces {
		forces[i] = make([]float64, e.System.Dims)
	}
	
	activeIndices := e.System.GetActiveIndices()
	if len(activeIndices) == 0 {
		return forces
	}
	
	// Parallélisation par chunks
	chunkSize := (len(activeIndices) + e.NWorkers - 1) / e.NWorkers
	var wg sync.WaitGroup
	
	for w := 0; w < e.NWorkers; w++ {
		start := w * chunkSize
		if start >= len(activeIndices) {
			break
		}
		end := start + chunkSize
		if end > len(activeIndices) {
			end = len(activeIndices)
		}
		
		wg.Add(1)
		go func(indices []int) {
			defer wg.Done()
			
			for _, i := range indices {
				// Appliquer chaque loi
				for _, law := range e.Laws {
					force := law.ComputeForce(e.System, i)
					for d := 0; d < e.System.Dims; d++ {
						forces[i][d] += force[d]
					}
				}
			}
		}(activeIndices[start:end])
	}
	
	wg.Wait()
	return forces
}

// UpdateStates met à jour états et vitesses
func (e *Executor) UpdateStates(forces [][]float64, dt float64) {
	e.System.mu.Lock()
	defer e.System.mu.Unlock()
	
	for i, entity := range e.System.Entities {
		if entity.Frozen {
			continue
		}
		
		// Intégration d'Euler
		for d := 0; d < e.System.Dims; d++ {
			entity.Velocity[d] += forces[i][d] * dt
			entity.State[d] += entity.Velocity[d] * dt
		}
	}
}

// CheckFreezing détecte et freeze entités convergées
func (e *Executor) CheckFreezing(threshold float64) int {
	e.System.mu.Lock()
	defer e.System.mu.Unlock()
	
	newlyFrozen := 0
	
	for _, entity := range e.System.Entities {
		if entity.Frozen {
			continue
		}
		
		// Énergie cinétique de l'entité
		energySq := 0.0
		for _, v := range entity.Velocity {
			energySq += v * v
		}
		
		if energySq < threshold*threshold {
			entity.Frozen = true
			for d := range entity.Velocity {
				entity.Velocity[d] = 0.0
			}
			newlyFrozen++
		}
	}
	
	return newlyFrozen
}

// Run exécute évolution complète
func (e *Executor) Run(maxSteps int, freezeThreshold, dt float64) *ExecutionResult {
	stepsExecuted := 0
	converged := false
	
	for step := 0; step < maxSteps; step++ {
		stepsExecuted = step + 1
		
		// Calculer forces
		forces := e.ComputeForcesParallel()
		
		// Mettre à jour états
		e.UpdateStates(forces, dt)
		
		// Check freezing
		e.CheckFreezing(freezeThreshold)
		
		// Historique
		e.History.Energy = append(e.History.Energy, e.System.KineticEnergy())
		frozenCount := e.System.Size - len(e.System.GetActiveIndices())
		e.History.FrozenCount = append(e.History.FrozenCount, frozenCount)
		e.History.ActiveCount = append(e.History.ActiveCount, len(e.System.GetActiveIndices()))
		
		// Convergence complète?
		if frozenCount == e.System.Size {
			converged = true
			break
		}
	}
	
	return &ExecutionResult{
		States:      extractStates(e.System),
		FrozenMask:  extractFrozenMask(e.System),
		History:     e.History,
		Converged:   converged,
		Steps:       stepsExecuted,
	}
}

// ExecutionResult résultat d'exécution
type ExecutionResult struct {
	States     [][]float64
	FrozenMask []bool
	History    *History
	Converged  bool
	Steps      int
}

func extractStates(system *System) [][]float64 {
	states := make([][]float64, system.Size)
	for i, e := range system.Entities {
		states[i] = make([]float64, system.Dims)
		copy(states[i], e.State)
	}
	return states
}

func extractFrozenMask(system *System) []bool {
	mask := make([]bool, system.Size)
	for i, e := range system.Entities {
		mask[i] = e.Frozen
	}
	return mask
}

// JSON structures for communication
type InputPayload struct {
	Entities EntitiesData `json:"entities"`
	Laws     []LawData    `json:"laws"`
	Config   ConfigData   `json:"config"`
}

type EntitiesData struct {
	States     [][]float64 `json:"states"`
	Velocities [][]float64 `json:"velocities"`
	FrozenMask []bool      `json:"frozen_mask"`
	Size       int         `json:"size"`
	Dims       int         `json:"dims"`
}

type LawData struct {
	Type   string                 `json:"type"`
	Params map[string]interface{} `json:"params"`
}

type ConfigData struct {
	MaxSteps        int     `json:"max_steps"`
	FreezeThreshold float64 `json:"freeze_threshold"`
	Dt              float64 `json:"dt"`
}

type OutputPayload struct {
	States     [][]float64 `json:"states"`
	FrozenMask []bool      `json:"frozen_mask"`
	History    *History    `json:"history"`
	Converged  bool        `json:"converged"`
	Steps      int         `json:"steps"`
}

// BuildSystem construit système depuis données JSON
func BuildSystem(data EntitiesData) *System {
	system := NewSystem(data.Size, data.Dims)
	
	for i := 0; i < data.Size; i++ {
		copy(system.Entities[i].State, data.States[i])
		copy(system.Entities[i].Velocity, data.Velocities[i])
		system.Entities[i].Frozen = data.FrozenMask[i]
	}
	
	return system
}

// BuildLaw construit loi depuis données JSON
func BuildLaw(data LawData) Law {
	switch data.Type {
	case "Attraction":
		strength := 1.0
		if s, ok := data.Params["strength"].(float64); ok {
			strength = s
		}
		
		var target []float64
		if t, ok := data.Params["target"].([]interface{}); ok {
			target = make([]float64, len(t))
			for i, v := range t {
				target[i] = v.(float64)
			}
		}
		
		return &AttractionLaw{Target: target, Strength: strength}
		
	case "Repulsion":
		strength := 1.0
		radius := 1.0
		if s, ok := data.Params["strength"].(float64); ok {
			strength = s
		}
		if r, ok := data.Params["radius"].(float64); ok {
			radius = r
		}
		return &RepulsionLaw{Strength: strength, Radius: radius}
		
	case "Cooling":
		damping := 0.1
		if d, ok := data.Params["damping"].(float64); ok {
			damping = d
		}
		return &CoolingLaw{Damping: damping}
		
	case "Alignment":
		strength := 0.5
		radius := 0.0
		if s, ok := data.Params["strength"].(float64); ok {
			strength = s
		}
		if r, ok := data.Params["radius"].(float64); ok {
			radius = r
		}
		return &AlignmentLaw{Strength: strength, Radius: radius}
	}
	
	return nil
}

// ProcessRequest traite requête complète
func ProcessRequest(input []byte) ([]byte, error) {
	// Parser input
	var payload InputPayload
	if err := json.Unmarshal(input, &payload); err != nil {
		return nil, fmt.Errorf("failed to parse input: %w", err)
	}
	
	// Construire système
	system := BuildSystem(payload.Entities)
	
	// Construire lois
	laws := []Law{}
	for _, lawData := range payload.Laws {
		law := BuildLaw(lawData)
		if law != nil {
			laws = append(laws, law)
		}
	}
	
	// Créer executor
	executor := NewExecutor(system, laws)
	
	// Exécuter
	result := executor.Run(
		payload.Config.MaxSteps,
		payload.Config.FreezeThreshold,
		payload.Config.Dt,
	)
	
	// Construire output
	output := OutputPayload{
		States:     result.States,
		FrozenMask: result.FrozenMask,
		History:    result.History,
		Converged:  result.Converged,
		Steps:      result.Steps,
	}
	
	// Sérialiser
	return json.Marshal(output)
}
