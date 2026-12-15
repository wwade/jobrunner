job
===

Job runner with logging

|Build Status|
|PyPI Release|

Installation
------------

Install system-wide:

.. code:: console

    $ pip install shell-jobrunner

Install just for the current user:

.. code:: console

    $ pip install --user shell-jobrunner

Uninstallation
--------------

.. code:: console

    $ pip uninstall jobrunner

Examples
--------

-  Run ``sleep 5`` in the background

   .. code:: console

       $ job sleep 5

-  Run ``ls`` when the last job finishes and it passed (exit code 0)

   .. code:: console

       $ job -B. ls

-  Run ``ls`` when last job finishes (pass / fail)

   .. code:: console

       $ job -b. ls

-  Monitor job execution

   .. code:: console

       $ job -W
       Sat Aug 10, 2019 20:48:23  No jobs running, load: 0/0/0

-  Retry a job

   .. code:: console

       $ job --retry ls

Query Examples
~~~~~~~~~~~~~~

**NOTE** ``.`` is available as an alias to the most recently executed
job (as in the Examples above).

-  View recently executed job log file

   .. code:: console

       $ job ls
       $ view `job`   # Opens the output from ls using "view"

-  View two most recently executed

   .. code:: console

       $ job echo 1
       $ job echo 2
       $ view `job -n0 -n1`

-  Query by job name

   .. code:: console

       $ job echo foo
       $ job echo bar
       $ view `job -g foo`

-  Show job info by name

   .. code:: console

       $ job ls
       $ job -s ls

Configuration
-------------

| The default configuration file location is ``~/.config/jobrc``, but can be
| overridden using the --rc-file option.

Sample rcfile:
~~~~~~~~~~~~~~

.. code:: aconf

    [mail]
    program = mail
    # For notifications over chat applications (like Google Chat), use chatmail as
    # your mail program instead. "chatmail" must be specified rather than a differently
    # named link to the script, else some options provided to job (such as --rc-file)
    # will not be passed through to it.
    # program = chatmail
    domain = example.com
    [ui]
    watch reminder = full|summary  # default=summary
    # Number of inactive jobs to show with -L; use 0 to show all.
    list inactive = 10
    [chatmail]
    at all = all|none|no id # default=none
    reuse threads = true|false # default true
    [chatmail.google-chat-userhooks]
    user1 = https://chat.googleapis.com/v1/spaces/...
    [chatmail.google-chat-userids]
    # Retrieve this using your browser inspector on an existing mention of this user.
    # It should show up as "user/some_long_integer" somewhere in the span's metadata.
    user1 = <long integer>

System Notifications (Systemd user service example)
---------------------------------------------------

If you want to enable notifications when jobs finish, one way to do this is to use the --notifier
argument.

``~/.config/systemd/user/job-notify.service``:

.. code:: aconf

    [Unit]
    Description=Jobrunner Notifier

    [Service]
    Type=simple
    ExecStart=env job --notifier jsonNotify.py
    RestartSec=30
    Restart=always

    [Install]
    WantedBy=default.target

``~/.local/bin/jsonNotify.py``:

.. code:: python

    #!/usr/bin/env python3

    from json import load
    import subprocess
    from sys import stdin

    cmd = ["notify-send"]
    data = load(stdin)
    rc = data.get("rc", 0)
    if rc != 0:
        cmd += ["--urgency=critical"]
    cmd += [data["subject"], data["body"]]
    subprocess.run(cmd)


Hacking
-------

Primary workflow
~~~~~~~~~~~~~~~~

Install uv and Python 3.10 or newer, then create the development environment
and run the full suite:

.. code:: console

    uv sync --locked
    ./format.sh
    ./test.sh

Run the Python 3.9 smoke test with ``./test.sh --smoke --python 3.9``. The
Docker launcher runs the same smoke test on 3.9 and the full suite on newer
versions:

.. code:: console

    ./test-docker.py --versions 3.9 3.10 3.11 3.12

Set ``UV_DEFAULT_INDEX`` to use a PyPI mirror when installing uv in the container.

.. |Build Status| image:: https://dev.azure.com/wadecarpenter/jobrunner/_apis/build/status/wwade.jobrunner%20(azure%20native)?branchName=main
   :target: https://dev.azure.com/wadecarpenter/jobrunner/_build/latest?definitionId=2&branchName=main

.. |PyPI Release| image:: https://badge.fury.io/py/shell-jobrunner.svg
   :target: https://badge.fury.io/py/shell-jobrunner
