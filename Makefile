clean:
	if [ -f "zephyr" ]; then rm ./zephyr; fi

zephyr-cmd:
	go build ./cmd/zephyr

all:
	make zephyr-cmd

