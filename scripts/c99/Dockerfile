ARG BASE_IMAGE
FROM ${BASE_IMAGE}

USER root
ENV MOON_HOME=/opt/moon
ENV PATH="/opt/moon/bin:${PATH}"
ARG MOONBIT_VERSION=latest
RUN command -v curl && command -v cc && command -v python3 \
    && curl -fsSL https://cli.moonbitlang.com/install/unix.sh -o /tmp/install-moonbit.sh \
    && bash /tmp/install-moonbit.sh "${MOONBIT_VERSION}" \
    && rm /tmp/install-moonbit.sh \
    && chmod -R a+rX /opt/moon \
    && printf '%s\n' 'export MOON_HOME=/opt/moon' 'export PATH=/opt/moon/bin:$PATH' \
        > /etc/profile.d/moonbit.sh
USER agent
RUN bash -lc 'moon version && moonc -v && cc --version && python3 --version'
USER root
WORKDIR /workspace
