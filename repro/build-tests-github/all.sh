#!/bin/bash
# Usage, in the web container: all.sh <label> <refuse|quota|timeout|open> [full]
# Runs the four tests, three at a time. Without "full", one method of GenerateThemeTest.
H=$(cd "$(dirname "$0")" && pwd); B=core/tests/Drupal/BuildTests
$H/github.sh $2
G='--filter testContribStarterkitDevSnapshot$'; [ "$3" = full ] && G=
xargs -P 3 -L 1 $H/run.sh <<T
$1-$2-generate $B/Command/GenerateThemeTest.php${G:+ $G}
$1-$2-isolated $B/Composer/Component/ComponentsIsolatedBuildTest.php
$1-$2-tagged $B/Composer/Component/ComponentsTaggedReleaseTest.php
$1-$2-unpack $B/Composer/Plugin/Unpack/Functional/UnpackRecipeTest.php --filter testUnpackWithComposerMergePlugin
T
$H/github.sh open
