"""Start the course project's original AppStarter with the local cases profile."""
import os
from hashlib import sha256
import subprocess
import sys
import zipfile
from pathlib import Path

root = Path(__file__).resolve().parent
jar = root / "core-starter/target/core-starter-1.0.0-executable.jar"
if not jar.exists():
    raise SystemExit("Build first: mvn -s maven-settings.xml -DskipTests install")
environment = dict(os.environ, PYTHON_EXECUTABLE=sys.executable)
runtime = root / ".runtime" / ("cases-" + sha256(jar.read_bytes()).hexdigest()[:16])
runtime.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(jar) as archive:
    for entry in archive.infolist():
        if entry.filename.startswith("BOOT-INF/classes/"):
            relative = entry.filename.removeprefix("BOOT-INF/classes/")
            if relative and not entry.is_dir():
                target = runtime / "classes" / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(archive.read(entry))
        elif entry.filename.startswith("BOOT-INF/lib/") and entry.filename.endswith(".jar"):
            target = runtime / "lib" / Path(entry.filename).name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(archive.read(entry))
classpath = str(runtime / "classes") + os.pathsep + str(runtime / "lib/*")
try:
    subprocess.run(["java", "-Dfile.encoding=UTF-8", "-cp", classpath,
        "com.horsecoder.common.whuTalent.core.AppStarter",
        "--spring.profiles.active=cases", "--spring.cloud.bootstrap.enabled=false",
        "--server.address=127.0.0.1", "--server.port=" + os.environ.get("CASE_BACKEND_PORT", "39915")],
        cwd=root, env=environment, check=True)
except KeyboardInterrupt:
    pass
