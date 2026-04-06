"""Configuration parsing and validation for the maze CLI application."""

from typing import Union
import re


class Parser:
    """Parse and validate a maze configuration file.

    Attributes:
        file_name: Path to the configuration file.
        required_keys: Mandatory keys that must appear in the config.
    """

    def __init__(self, file_name: str) -> None:
        """Initialize the parser with a config path.

        Args:
            file_name: Path to the configuration file.
        """
        self.file_name = file_name
        self.required_keys = ["width", "height", "entry", "exit",
                              "output_file", "perfect"]

    def read_config_file(self) -> list[str]:
        """Read config file lines while ignoring comments and empty lines.

        Returns:
            A list of normalized config lines.

        Raises:
            ValueError: If the file has no usable lines.
        """
        result = []
        try:
            with open(self.file_name, "r") as f:
                for line in f:
                    stripped = line.strip()
                    if not stripped or stripped.startswith("#"):
                        continue
                    result.append(line.strip())
        except (Exception) as e:
            print("Error:", e)
        if not result:
            raise ValueError("Config file is empty or contains only comments")
        return result

    def keys_validation(self) -> tuple[bool, Union[dict[str, str], None]]:
        """Validate config keys and normalize values.

        Returns:
            A tuple ``(ok, config_dict)`` where ``ok`` indicates validity.
        """

        try:
            lines = self.read_config_file()
            count = 0
            required_keys = self.required_keys
            config_dict = {}

            for line in lines:
                if "=" not in line:
                    continue
                key, value = line.split("=", 1)
                config_dict[key.lower().strip()] = re.sub(r"\s+", "", value)

            # check the keys are valid
            for k, _ in config_dict.items():
                if k in required_keys:
                    count += 1

            if (len(required_keys) == count and
                    len(required_keys) == len(config_dict)):
                return True, config_dict
            else:
                if (len(config_dict) == 7
                    and "seed" in list(
                        map(lambda x: x.lower(), config_dict.keys()))):
                    return True, config_dict
                else:
                    raise ValueError("Unkown or missing key")

        except Exception as e:
            print("Error:", e)
            return False, None

    def values_validation(self) -> tuple[bool, Union[dict[str, str], None]]:
        """Validate key values and semantic constraints.

        Returns:
            A tuple ``(ok, config_dict)`` where ``ok`` indicates validity.
        """

        try:
            valid, keys = self.keys_validation()

            if not valid or keys is None:
                return False, None

            for dim in ("width", "height"):
                v = int(keys[dim])
                if v <= 0:
                    raise ValueError(f"{dim.capitalize()} must be "
                                     "strict positive integer (> 0)")

            width = int(keys["width"])
            height = int(keys["height"])

            for point in ("entry", "exit"):
                parts = keys[point].split(",")
                if len(parts) != 2:
                    raise ValueError(f"{point.capitalize()} must have "
                                     "2 values")
                x, y = int(parts[0]), int(parts[1])
                if x < 0 or y < 0:
                    raise ValueError(f"{point.capitalize()} coordinates must"
                                     " be non-negative")
                if x >= width or y >= height:
                    raise ValueError(
                        f"{point.capitalize()} out of bounds: "
                        f"got ({x},{y}), max is ({width - 1},{height - 1})"
                    )

            if not keys["output_file"]:
                raise ValueError("Output file is not valid")

            if keys["perfect"] not in ("True", "False"):
                raise ValueError("Perfect must be True or False")

            if "seed" in keys:
                try:
                    int(keys["seed"])
                except Exception:
                    raise ValueError("Seed value not valid")

            return True, keys

        except Exception as e:
            print("Error:", e)
            return False, None

    def validation_pipeline(self) -> tuple[bool, Union[dict[str, str], None]]:
        """Run full key/value validation for a config file.

        Returns:
            A tuple ``(ok, config_dict)`` after the validation pipeline.
        """

        # Step 1: config keys validation
        valid, _ = self.keys_validation()
        if not valid:
            return False, None

        # Step 2: config data values validation
        valid, result = self.values_validation()
        if not valid:
            return False, result

        return True, result


if __name__ == "__main__":

    parser = Parser("config_file.txt")
    is_true, config_data = parser.validation_pipeline()
    print(is_true)
    print(config_data)
