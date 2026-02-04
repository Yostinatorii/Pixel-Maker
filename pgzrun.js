// Minimal pgzrun.js loader for running Pygame Zero in the browser via Skulpt

// NOTE: This is a simplified version intended for small games.
// For full features, see the original pgzero-web project.

(function () {
    function loadScript(url, callback) {
        var s = document.createElement('script');
        s.src = url;
        s.onload = callback;
        document.head.appendChild(s);
    }

    function loadPygameZero(pyFile) {
        // Load Skulpt and its standard library
        loadScript("https://cdn.jsdelivr.net/npm/skulpt@1.2.0/dist/skulpt.min.js", function () {
            loadScript("https://cdn.jsdelivr.net/npm/skulpt@1.2.0/dist/skulpt-stdlib.js", function () {
                startPygameZero(pyFile);
            });
        });
    }

    function builtinRead(x) {
        if (Sk.builtinFiles === undefined || Sk.builtinFiles["files"][x] === undefined) {
            throw "File not found: '" + x + "'";
        }
        return Sk.builtinFiles["files"][x];
    }

    function startPygameZero(pyFile) {
        var canvas = document.createElement("canvas");
        canvas.width = 800;
        canvas.height = 600;
        document.body.appendChild(canvas);

        Sk.configure({
            output: function () {},
            read: builtinRead,
            __future__: Sk.python3,
            python3: true,
            inputfunTakesPrompt: true
        });

        // Provide a very small Pygame Zero-like API
        var pgz = {};

        pgz.screen = {
            _ctx: canvas.getContext("2d"),
            clear: function () {
                this._ctx.fillStyle = "black";
                this._ctx.fillRect(0, 0, canvas.width, canvas.height);
            },
            fill: function (color) {
                this._ctx.fillStyle = colorToCss(color);
                this._ctx.fillRect(0, 0, canvas.width, canvas.height);
            },
            draw: {
                filled_rect: function (rect, color) {
                    var ctx = pgz.screen._ctx;
                    ctx.fillStyle = colorToCss(color);
                    ctx.fillRect(rect.x, rect.y, rect.w, rect.h);
                },
                rect: function (rect, color) {
                    var ctx = pgz.screen._ctx;
                    ctx.strokeStyle = colorToCss(color);
                    ctx.strokeRect(rect.x, rect.y, rect.w, rect.h);
                },
                line: function (p1, p2, color) {
                    var ctx = pgz.screen._ctx;
                    ctx.strokeStyle = colorToCss(color);
                    ctx.beginPath();
                    ctx.moveTo(p1[0], p1[1]);
                    ctx.lineTo(p2[0], p2[1]);
                    ctx.stroke();
                },
                text: function (text, pos, options) {
                    var ctx = pgz.screen._ctx;
                    ctx.fillStyle = (options && options.color) ? options.color : "white";
                    ctx.font = "16px monospace";
                    ctx.fillText(text, pos[0], pos[1]);
                }
            }
        };

        pgz.Rect = function (pos, size) {
            return { x: pos[0], y: pos[1], w: size[0], h: size[1] };
        };

        pgz.keys = {
            ONE: "Digit1",
            TWO: "Digit2",
            THREE: "Digit3",
            RETURN: "Enter",
            R: "KeyR",
            LEFT: "ArrowLeft",
            RIGHT: "ArrowRight",
            SPACE: "Space"
        };

        pgz.keyboard = {};
        var keyState = {};
        window.addEventListener("keydown", function (e) {
            keyState[e.code] = true;
        });
        window.addEventListener("keyup", function (e) {
            keyState[e.code] = false;
        });

        Object.defineProperty(pgz.keyboard, "left", {
            get: function () { return !!keyState["ArrowLeft"]; }
        });
        Object.defineProperty(pgz.keyboard, "right", {
            get: function () { return !!keyState["ArrowRight"]; }
        });
        Object.defineProperty(pgz.keyboard, "space", {
            get: function () { return !!keyState["Space"]; }
        });

        // Expose pgz objects to Skulpt
        Sk.builtins.screen = pgz.screen;
        Sk.builtins.Rect = pgz.Rect;
        Sk.builtins.keys = pgz.keys;
        Sk.builtins.keyboard = pgz.keyboard;

        function colorToCss(c) {
            if (typeof c === "string") return c;
            if (Array.isArray(c)) {
                return "rgb(" + c[0] + "," + c[1] + "," + c[2] + ")";
            }
            return "white";
        }

        function runPython(code) {
            Sk.misceval.asyncToPromise(function () {
                return Sk.importMainWithBody("<stdin>", false, code, true);
            }).then(function (mod) {
                // Start game loop if update/draw exist
                var g = Sk.globals;
                var update = g["update"];
                var draw = g["draw"];

                function loop() {
                    if (update) {
                        Sk.misceval.callsimOrSuspend(update);
                    }
                    if (draw) {
                        Sk.misceval.callsimOrSuspend(draw);
                    }
                    requestAnimationFrame(loop);
                }
                loop();
            }, function (err) {
                console.error(err.toString());
            });
        }

        // Load the Python file
        fetch(pyFile)
            .then(function (r) { return r.text(); })
            .then(function (code) {
                runPython(code);
            })
            .catch(function (e) {
                console.error("Failed to load Python file:", e);
            });
    }

    // Expose globally
    window.loadPygameZero = loadPygameZero;
})();
