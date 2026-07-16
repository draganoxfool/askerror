import askerror
askerror.install()

def load_settings(path):
    with open(path) as f:
        return f.read()

def init_app():
    settings = load_settings("config.toml")
    print(settings)

def main():
    print("Starting application...")
    init_app()

if __name__ == "__main__":
    main()
