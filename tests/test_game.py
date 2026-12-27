"""The name the player types in at the start."""
from unittest.mock import patch

import pytest

from GeneralGame.game import TerminalGame
from GeneralGame.helper_functions import encode_text


class _Game(TerminalGame):
    def start(self):
        pass

    def stop(self):
        pass


def _play(*answers):
    with patch("builtins.input", side_effect=answers):
        return _Game()


@pytest.mark.parametrize("refused", ["Jürgen", "Zoë", "T0m", "Al", ""])
def test_a_name_the_cipher_cannot_use_is_asked_again(refused, capsys):
    game = _play(refused, "Juergen", "yes")
    assert game.player.name == "Juergen"
    assert "three LETTERS" in capsys.readouterr().out
    assert encode_text("some text", game.player.name)
