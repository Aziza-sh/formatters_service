FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV PATH="/root/.cargo/bin:${PATH}"

RUN apt-get update && apt-get upgrade -y && \
    apt-get install -y --no-install-recommends \
        python3 python3-pip python3-venv \
        curl wget unzip git gnupg lsb-release ca-certificates \
        build-essential pkg-config libicu-dev libcurl4-openssl-dev libssl-dev clang \
        golang-go fpc fp-utils fp-docs gfortran php-cli php-mbstring php-xml php-curl \
        openjdk-17-jre-headless ruby-full r-base xz-utils \
    && rm -rf /var/lib/apt/lists/*

# --- Python ---
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r /tmp/requirements.txt \
    && pip install --no-cache-dir fprettify



# --- .NET SDK 8.0 + CSharpier ---
RUN apt-get install -y wget ca-certificates && \
    wget https://dot.net/v1/dotnet-install.sh -O /tmp/dotnet-install.sh && \
    chmod +x /tmp/dotnet-install.sh && \
    /tmp/dotnet-install.sh --channel 8.0 --install-dir /usr/share/dotnet && \
    ln -s /usr/share/dotnet/dotnet /usr/local/bin/dotnet && \
    rm /tmp/dotnet-install.sh && \
    dotnet --info && \
    dotnet tool install --global CSharpier && \
    ln -s /root/.dotnet/tools/csharpier /usr/local/bin/csharpier && \
    csharpier --version


# --- Swift + SwiftFormat ---
RUN apt-get update && apt-get install -y \
    curl git libssl-dev libicu-dev libxml2 wget xz-utils unzip && \
    rm -rf /var/lib/apt/lists/*
    
ENV SWIFT_VERSION=5.9.2
RUN wget https://swift.org/builds/swift-${SWIFT_VERSION}-release/ubuntu2204/swift-${SWIFT_VERSION}-RELEASE/swift-${SWIFT_VERSION}-RELEASE-ubuntu22.04.tar.gz -O /tmp/swift.tar.gz && \
    tar xzf /tmp/swift.tar.gz -C /usr/share && \
    ln -s /usr/share/swift-${SWIFT_VERSION}-RELEASE-ubuntu22.04/usr/bin/swift /usr/local/bin/swift && \
    rm /tmp/swift.tar.gz

RUN wget https://github.com/nicklockwood/SwiftFormat/releases/download/0.52.11/swiftformat_linux.zip -O /tmp/swiftformat.zip && \
    unzip /tmp/swiftformat.zip -d /usr/local/bin && \
    mv /usr/local/bin/swiftformat_linux /usr/local/bin/swiftformat && \
    chmod +x /usr/local/bin/swiftformat && \
    rm -rf /usr/local/bin/__MACOSX /tmp/swiftformat.zip

ENV LD_LIBRARY_PATH="/usr/share/swift-${SWIFT_VERSION}-RELEASE-ubuntu22.04/usr/lib/swift/linux:$LD_LIBRARY_PATH"

# --- C / C++ formatter ---
RUN apt-get install -y clang-format && rm -rf /var/lib/apt/lists/*

# --- PHP + php-cs-fixer ---
RUN curl -L https://github.com/PHP-CS-Fixer/PHP-CS-Fixer/releases/latest/download/php-cs-fixer.phar \
    -o /usr/local/bin/php-cs-fixer && chmod +x /usr/local/bin/php-cs-fixer

# --- Node.js + Prettier ---
RUN curl -fsSL https://deb.nodesource.com/setup_18.x | bash - && \
    apt-get install -y nodejs && npm install -g prettier && rm -rf /var/lib/apt/lists/*

# --- Kotlin + ktlint ---
RUN KTLINT_TAG=$(curl -s https://api.github.com/repos/pinterest/ktlint/releases/latest | grep '"tag_name"' | cut -d '"' -f4) && \
    curl -fL "https://github.com/pinterest/ktlint/releases/download/${KTLINT_TAG}/ktlint" -o /usr/local/bin/ktlint && \
    chmod +x /usr/local/bin/ktlint

# --- Dart SDK ---
RUN DART_SDK_URL="https://storage.googleapis.com/dart-archive/channels/stable/release/latest/sdk/dartsdk-linux-x64-release.zip" && \
    wget -q "$DART_SDK_URL" -O /tmp/dartsdk.zip && \
    unzip /tmp/dartsdk.zip -d /usr/lib/dart && \
    ln -sf /usr/lib/dart/dart-sdk/bin/dart /usr/local/bin/dart && \
    rm /tmp/dartsdk.zip

# --- R + styler ---
RUN R -e "install.packages('styler', repos='https://cloud.r-project.org/')"

# --- Ruby + RuboCop ---
RUN gem install rubocop --no-document

# --- Rust + rustfmt ---
RUN curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y && \
    ln -s /root/.cargo/bin/rustfmt /usr/local/bin/rustfmt

# --- Pascal formatter via ptop ---
RUN ln -s /usr/bin/ptop /usr/local/bin/pascalbeautifier

# --- shfmt версии 3.12.0 ---
RUN wget --inet4-only -O /usr/local/bin/shfmt \
    https://github.com/mvdan/sh/releases/download/v3.12.0/shfmt_v3.12.0_linux_amd64 && \
    chmod +x /usr/local/bin/shfmt


# --- Java Formatting Environment ---
RUN apt-get install -y openjdk-17-jdk-headless clang-format && \
    rm -rf /var/lib/apt/lists/*

RUN echo '#!/bin/bash\nclang-format -style=Google "$@"' > /usr/local/bin/java-format && \
    chmod +x /usr/local/bin/java-format

# --- Environment setup ---
WORKDIR /app
COPY . /app

EXPOSE 8000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
