import askerror

askerror.install()

print("About to trigger an AttributeError...\n")

items = None
items.append("hello")
