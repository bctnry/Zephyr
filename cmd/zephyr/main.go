package main

import (
	"os"
	"path"
)

func ZephyrRepoInit(rootDir string) error {
	r := path.Join(rootDir, ".zephyr")
	err := os.Mkdir(r, 0644|os.ModeDir)
	if err != nil { return err }
	err = os.WriteFile(path.Join(r, "remote"), []byte{}, 0644)
	if err != nil { return err }
	err = os.WriteFile(path.Join(r, "variants"), []byte{}, 0644)
	if err != nil { return err }
	err = os.WriteFile(path.Join(r, "current_variant"), []byte{}, 0644)
	if err != nil { return err }
	err = os.WriteFile(path.Join(r, "config.ini"), []byte{}, 0644)
	if err != nil { return err }
	err = os.WriteFile(path.Join(r, "merge_status"), []byte{}, 0644)
	if err != nil { return err }

	r := path.Join(r, "snapshot")
	err := os.Mkdir(r, 0644|os.ModeDir)
	if err != nil { return err }
	
	r := path.Join(r, "fileset")
	err := os.Mkdir(r, 0644|os.ModeDir)
	if err != nil { return err }
	
	r := path.Join(r, "data")
	err := os.Mkdir(r, 0644|os.ModeDir)
	if err != nil { return err }
	return nil
}

func ZephyrNext(rootDir string) error {
}

func main() {
	println("hello world")
}
