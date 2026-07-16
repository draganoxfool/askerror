from askerror import config

config.output.color = True
config.output.show_variables = True
config.output.show_history = False
config.save()

print("Current config:")
print(config.to_dict())
print(f"\nConfig file: {config._data}")
