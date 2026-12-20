*** Settings ***
Documentation     Renode test suite template. Assert outcomes, not
...               initialization messages. Take keyword signatures and
...               object names from the installed simulator version.
# Resource        ${RENODEKEYWORDS}    # provided by renode-test
Suite Setup       Setup
Suite Teardown    Teardown
Test Tags         boot

*** Variables ***
${PLATFORM}       ${CURDIR}/../boards/board.repl
${IMAGE}          ${CURDIR}/../build/firmware.elf

*** Test Cases ***
Boot Reaches Console
    [Documentation]    Claim C-001: console banner after reset.
    ...                Class: SUPPORTED | APPROXIMATE | MISSING | UNVERIFIED
    Fail    TODO: implement the first check from the claims list

*** Keywords ***
Setup
    # Load the platform and image exactly once per suite.
    Execute Command    mach create "target"
    Execute Command    machine LoadPlatformDescription @${PLATFORM}
    Execute Command    sysbus LoadELF @${IMAGE}

Teardown
    Execute Command    pause
    Execute Command    mach destroy "target"
