# Build natively on the development machine with Alpine's armv7 musl sysroot.
FROM --platform=linux/arm/v7 alpine:3.21@sha256:bc21487101ae47172509130ee1092cc273a831968d64b617776d1f69c81e42ab AS target
RUN apk add --no-cache musl-dev

FROM debian:trixie-slim@sha256:faa19aad47c2bab02ff384beff2e98af8a452d6a089015a639b502e123d48979
RUN apt-get update && apt-get install -y --no-install-recommends \
        wabt gcc-arm-linux-gnueabihf make && rm -rf /var/lib/apt/lists/*
COPY --from=target /usr/include/ /arm/include/
COPY --from=target /usr/lib/crt*.o /usr/lib/libc.a /arm/lib/
WORKDIR /build
