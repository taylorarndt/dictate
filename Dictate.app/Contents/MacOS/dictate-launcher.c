#include <stdlib.h>
#include <signal.h>
#include <unistd.h>
#include <sys/wait.h>

static pid_t child_pid = 0;

static void forward_signal(int sig) {
    if (child_pid > 0)
        kill(child_pid, sig);
}

int main(int argc, char *argv[]) {
    signal(SIGTERM, forward_signal);
    signal(SIGINT, forward_signal);

    child_pid = fork();
    if (child_pid == 0) {
        /* child: exec python */
        char *python = "/Library/Frameworks/Python.framework/Versions/3.12/bin/python3";
        char *args[] = {python, "-u", "-m", "dictate", NULL};
        char *env[] = {
            "PATH=/Library/Frameworks/Python.framework/Versions/3.12/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin",
            NULL
        };
        execve(python, args, env);
        _exit(1);
    }

    /* parent: wait for child */
    int status;
    waitpid(child_pid, &status, 0);
    return WIFEXITED(status) ? WEXITSTATUS(status) : 1;
}
