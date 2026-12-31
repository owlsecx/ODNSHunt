from __future__ import annotations

from typing import List, Set

# ─────────────────────────────────────────────────────────────────────────────
#  BUILT-IN WORDLIST  (500 entries)
# ─────────────────────────────────────────────────────────────────────────────

DEFAULT_WORDLIST: List[str] = [
    # Common infrastructure
    "www", "www1", "www2", "www3", "web", "web1", "web2",
    "webmail", "webdisk", "webstats", "webmin",
    "mail", "mail1", "mail2", "mail3", "email",
    "smtp", "smtp1", "smtp2", "pop", "pop3", "imap", "imap4",
    "mx", "mx1", "mx2", "mx3",
    "ns", "ns1", "ns2", "ns3", "ns4", "ns5",
    "dns", "dns1", "dns2", "dns3",
    # Dev / Staging
    "dev", "dev1", "dev2", "dev3",
    "staging", "stage", "stg",
    "test", "test1", "test2", "testing",
    "beta", "alpha", "demo",
    "sandbox", "qa", "uat", "pre", "preprod",
    "lab", "lab1", "experiment",
    "rc", "canary", "nightly",
    # Admin / Management
    "admin", "administrator", "management", "manage",
    "panel", "cpanel", "whm", "plesk", "directadmin",
    "dashboard", "console", "portal", "control", "controlpanel",
    "sysadmin", "netadmin", "helpdesk", "servicedesk",
    "mgmt", "ops", "operations",
    # APIs & Services
    "api", "api1", "api2", "api3", "api-v1", "api-v2",
    "apis", "rest", "graphql", "grpc", "ws", "wss",
    "gateway", "gw", "proxy", "reverseproxy",
    "app", "app1", "app2", "apps", "application",
    "service", "services", "svc",
    "backend", "frontend", "client",
    "microservice", "micro",
    # CDN / Static
    "cdn", "cdn1", "cdn2",
    "static", "assets", "media", "img", "images",
    "image", "upload", "uploads", "files", "storage",
    "dl", "download", "downloads", "content",
    "resources", "res", "pub", "public",
    # Database / Backend
    "db", "db1", "db2", "db3",
    "mysql", "sql", "mariadb", "postgres", "postgresql",
    "mongo", "mongodb", "redis", "memcache", "memcached",
    "elastic", "elasticsearch", "kibana", "solr",
    "cassandra", "couchdb", "neo4j",
    "influxdb", "prometheus", "grafana",
    # Internal / VPN
    "vpn", "vpn1", "vpn2", "vpn3",
    "remote", "remoteworking", "rdp", "ssh", "sftp", "ftp",
    "intranet", "internal", "corp", "corporate",
    "office", "workspace", "extranet",
    "lan", "wan", "wireless", "wifi",
    # Collaboration
    "blog", "news", "forum", "wiki", "docs",
    "help", "support", "kb", "knowledge",
    "community", "chat", "slack", "teams", "mattermost",
    "conference", "meet", "jitsi", "zoom",
    "ticket", "tickets", "jira", "redmine",
    # E-commerce / Auth
    "shop", "store", "checkout", "cart",
    "pay", "payment", "payments", "billing",
    "secure", "ssl", "account", "accounts",
    "login", "auth", "oauth", "sso",
    "register", "signup", "signin",
    "profile", "user", "users", "member",
    "customer", "clients",
    # Monitoring / Logging
    "monitor", "monitoring", "status", "health",
    "metrics", "stats", "analytics", "log", "logs",
    "syslog", "logstash", "fluentd",
    "apm", "tracing", "opentelemetry",
    "uptime", "ping", "probe",
    # CI/CD / DevOps
    "git", "gitlab", "github", "gitea", "gogs",
    "ci", "cd", "jenkins", "build", "builds",
    "drone", "travis", "circle", "codebuild",
    "deploy", "deployment", "release",
    "registry", "docker", "dockerhub", "harbor",
    "k8s", "kubernetes", "helm", "rancher",
    "ansible", "puppet", "chef", "salt",
    # Cloud / Infra
    "cloud", "s3", "bucket",
    "lb", "haproxy", "nginx", "apache", "tomcat",
    "vps", "vm", "virtual",
    "sip", "video", "stream", "streaming", "live",
    "mobile", "m", "wap",
    "calendar", "autodiscover", "autoconfig", "wpad",
    # Mail extras
    "mta", "relay", "mailrelay",
    "bounce", "noreply", "no-reply",
    "newsletter", "campaigns",
    "mx-relay", "spam", "antispam", "filter",
    # Security
    "firewall", "fw", "ids", "ips", "waf",
    "vault", "secret", "secrets", "keycloak",
    "certbot", "acme", "pki", "ca",
    "2fa", "mfa", "otp",
    # Misc
    "old", "new", "backup", "bak", "archive", "legacy",
    "test1", "test2", "test3",
    "localhost", "gateway", "router",
    "switch", "core", "edge", "border",
    "io", "api-gateway",
    "rss", "feed", "feeds",
    "cron", "scheduler", "queue", "worker",
    "hook", "webhook", "hooks",
    "notify", "notification", "notifications",
    "push", "pushnotif",
    "translate", "i18n", "l10n",
    "geo", "maps", "location",
    "search", "index", "crawler",
    "partner", "partners", "affiliate",
    "ads", "adserver", "tracking",
    "crm", "erp", "hrm",
    "onboarding", "setup", "install",
    "connect", "connector", "integration",
    "migrate", "migration",
    "docs2", "docsite", "developer",
    "open", "openapi",
    "health2", "ping2",
    "alpha2", "beta2",
    "public", "private",
    "node", "node1", "node2",
    "host", "host1", "host2",
    "server", "server1", "server2",
    "infra", "network",
    "controller", "manager",
    "broker", "kafka", "rabbitmq", "activemq", "nats",
    "zookeeper",
    "ldap", "ad", "kerberos", "radius",
    "ntp", "time",
    "ftp2", "sftp2",
    "files2", "share", "fileshare",
    "teamcity", "bamboo",
    "sonarqube", "nexus", "artifactory",
    "splunk",
    "clickhouse",
    "airflow",
    "superset",
    "metabase",
    "redash",
    "minio",
    "pgadmin",
    "phpmyadmin",
    "portainer",
]

# Deduplicate while preserving order
_seen_wl: Set[str] = set()
_dedup_wl: List[str] = []
for _w in DEFAULT_WORDLIST:
    if _w not in _seen_wl:
        _seen_wl.add(_w)
        _dedup_wl.append(_w)
DEFAULT_WORDLIST = _dedup_wl
