"""Validate config.json structure and values for RP2040 hardware."""

_VALID_GPIO_RANGE = range(0, 29)  # GP0–GP28

_REQUIRED_KEYS = {
    'relays': ['relay01', 'relay02'],
    'rtc': ['sda', 'scl'],
    'sd_card': ['cs', 'sck', 'tx', 'rx'],
    'i2c_sensor': ['sda', 'scl'],
    'buttons': ['button01', 'button02', 'button03'],
    'motor': ['ai01', 'ai02', 'pwma'],
    'timeLimits': ['maxTime_chamber_OPEN', 'maxTime_chamber_CLOSE', 'maxTime_motor_ON'],
    'start_time': ['year', 'month', 'day', 'hour', 'minute', 'second', 'sync'],
}

# Optional timeLimits keys for the day/night wait (may be 0 or negative)
_DAY_NIGHT_KEYS = ('day_start_hour', 'day_end_hour',
                   'night_wait_factor', 'utc_offset_hours')


def validate_config(config):
    """Validate config dict. Returns list of error strings (empty = OK)."""
    errors = []

    # Check required top-level keys and sub-keys
    for section, keys in _REQUIRED_KEYS.items():
        if section not in config:
            errors.append(f'Missing section: {section}')
            continue
        for key in keys:
            if key not in config[section]:
                errors.append(f'Missing key: {section}.{key}')

    # Validate GPIO pin numbers
    gpio_sections = ['relays', 'buttons', 'motor', 'rtc', 'sd_card', 'i2c_sensor']
    for section in gpio_sections:
        if section not in config:
            continue
        for key, val in config[section].items():
            if isinstance(val, int) and val not in _VALID_GPIO_RANGE:
                errors.append(f'Invalid GPIO {section}.{key}={val} (must be 0-28)')

    # Validate timing limits are positive (day/night keys checked separately)
    if 'timeLimits' in config:
        limits = config['timeLimits']
        for key, val in limits.items():
            if key in _DAY_NIGHT_KEYS:
                continue
            if isinstance(val, (int, float)) and val <= 0:
                errors.append(f'Invalid timing {key}={val} (must be > 0)')

        # Optional day/night schedule
        start = limits.get('day_start_hour', 6)
        end = limits.get('day_end_hour', 18)
        if not (isinstance(start, int) and 0 <= start <= 23):
            errors.append(f'Invalid day_start_hour={start} (must be 0-23)')
        if not (isinstance(end, int) and 0 <= end <= 24):
            errors.append(f'Invalid day_end_hour={end} (must be 0-24)')
        if isinstance(start, int) and isinstance(end, int) and start >= end:
            errors.append(f'day_start_hour={start} must be < day_end_hour={end}')
        factor = limits.get('night_wait_factor', 3)
        if not (isinstance(factor, int) and factor >= 1):
            errors.append(f'Invalid night_wait_factor={factor} (must be int >= 1)')
        offset = limits.get('utc_offset_hours', 0)
        if not (isinstance(offset, int) and -12 <= offset <= 14):
            errors.append(f'Invalid utc_offset_hours={offset} (must be -12..14)')

    # Check id_sensor exists
    if 'id_sensor' not in config:
        errors.append('Missing key: id_sensor')

    return errors
