package main

import (
	"fmt"
	"io"
	"os"
)

func main() {
	// Lire JSON depuis STDIN
	input, err := io.ReadAll(os.Stdin)
	if err != nil {
		fmt.Fprintf(os.Stderr, "Error reading input: %v\n", err)
		os.Exit(1)
	}
	
	// Traiter requête
	output, err := ProcessRequest(input)
	if err != nil {
		fmt.Fprintf(os.Stderr, "Error processing request: %v\n", err)
		os.Exit(1)
	}
	
	// Écrire résultat sur STDOUT
	fmt.Println(string(output))
}
