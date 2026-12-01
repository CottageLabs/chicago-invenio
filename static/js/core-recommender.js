// Keeping a cached version of the CORE-recommender JS code since we're extensively overriding the styling.
// This obviously also allows us to tweak things more, but for now we're styling on top and tweaking translations only

(() => {
    "use strict";

    // CHICAGO CUSTOMISATION:
    // Pulled out CORE's translation JSON here for customisations
    // TODO: Request support for CORE custom translations

    const f = {
        "suggested_works": "CORE",
        "is_loading_works": "Laden der empfohlenen Werke...",
        "work_provided_by": "Quelle",
        "work_publisher": "Verlag",
        "work_year": "Jahr",
        "work_by": "von",
        "feedback_not_relevent": "Ich finde diese Empfehlung nicht relevant",
        "feedback_inappropriate": "Ich finde diese Empfehlung unangebracht",
        "no_more_recommendations": "Für dieses Dokument liegen keine Empfehlungen mehr vor. Bitte laden Sie die Seite neu, um mehr zu sehen.",
        "feedback_request_failed": "Leider können wir Ihr Feedback zur Zeit nicht bearbeiten. Bitte versuchen Sie es später noch einmal.",
        "recommender_unavailable": "Der Empfehlungsdienst ist zur Zeit leider nicht verfügbar.",
        "unknown_error": "Etwas ist schief gelaufen. Bitte versuchen Sie es später noch einmal.",
        "processing_request_unspecified_error": "Leider kann die Anfrage derzeit nicht bearbeitet werden. Wenn das Problem weiterhin besteht, wenden Sie sich bitte an den Systemadministrator.",
        "not_enough_date_to_generate_recommendations": "CORE hat keine ausreichenden Daten, um Empfehlungen zu diesem Dokument abgeben zu können.",
        "unable_to_process_request_unspecified_error": "Leider kann die Anfrage derzeit nicht bearbeitet werden."
    };

    const y = {
        "suggested_works": "CORE",
        "is_loading_works": "Loading suggested articles...",
        "work_provided_by": "Provided by",
        "work_publisher": "Publisher",
        "work_year": "Year",
        "work_by": "by",
        "feedback_not_relevent": "I find this recommendation not relevant",
        "feedback_inappropriate": "I find this recommendation inappropriate",
        "no_more_recommendations": "No more recommendations available for this document. Please reload the page to see more.",
        "feedback_request_failed": "Sorry, we are not able to process your feedback right now. Please try again later.",
        "recommender_unavailable": "Sorry the recommender service is unavailable at the moment.",
        "unknown_error": "Sorry, something went wrong but we can't be more specific",
        "not_enough_date_to_generate_recommendations": "CORE does not have enough data to provide recommendations about this document.",

        // CHICAGO: Custom error messages.
        "processing_request_unspecified_error": "We are unable to fetch recommendations from the external CORE recommender service.",
        "unable_to_process_request_unspecified_error": "The external CORE recommender service is unable to process this request at the moment."
    };



    var e = {
            772: (e, t, r) => {
                r.d(t, {
                    Z: () => u
                });
                var o = r(81),
                    n = r.n(o),
                    i = r(645),
                    a = r.n(i)()(n());
                a.push([e.id, '.recommender__output html,.recommender__output body,.recommender__output div,.recommender__output span,.recommender__output applet,.recommender__output object,.recommender__output iframe,.recommender__output h1,.recommender__output h2,.recommender__output h3,.recommender__output h4,.recommender__output h5,.recommender__output h6,.recommender__output p,.recommender__output blockquote,.recommender__output pre,.recommender__output a,.recommender__output abbr,.recommender__output acronym,.recommender__output address,.recommender__output big,.recommender__output cite,.recommender__output code,.recommender__output del,.recommender__output dfn,.recommender__output em,.recommender__output img,.recommender__output ins,.recommender__output kbd,.recommender__output q,.recommender__output s,.recommender__output samp,.recommender__output small,.recommender__output strike,.recommender__output strong,.recommender__output tt,.recommender__output var,.recommender__output b,.recommender__output u,.recommender__output i,.recommender__output center,.recommender__output dl,.recommender__output dt,.recommender__output dd,.recommender__output ol,.recommender__output ul,.recommender__output li,.recommender__output fieldset,.recommender__output form,.recommender__output label,.recommender__output legend,.recommender__output table,.recommender__output caption,.recommender__output tbody,.recommender__output tfoot,.recommender__output thead,.recommender__output tr,.recommender__output th,.recommender__output td,.recommender__output article,.recommender__output aside,.recommender__output canvas,.recommender__output details,.recommender__output embed,.recommender__output figure,.recommender__output figcaption,.recommender__output footer,.recommender__output header,.recommender__output hgroup,.recommender__output menu,.recommender__output nav,.recommender__output output,.recommender__output ruby,.recommender__output section,.recommender__output summary,.recommender__output time,.recommender__output mark,.recommender__output audio,.recommender__output video{border:none;font:inherit;font-size:100%;margin:0;padding:0;vertical-align:baseline}.recommender__output html{box-sizing:border-box}.recommender__output *,.recommender__output *:before,.recommender__output *:after{box-sizing:inherit}.recommender__output article,.recommender__output aside,.recommender__output details,.recommender__output figcaption,.recommender__output figure,.recommender__output footer,.recommender__output header,.recommender__output hgroup,.recommender__output main,.recommender__output nav,.recommender__output section,.recommender__output summary,.recommender__output main{display:block}.recommender__output audio,.recommender__output canvas,.recommender__output video{display:inline-block}.recommender__output body{margin:0}.recommender__output ul{list-style-type:none}.recommender__output a{background:rgba(0,0,0,0);text-decoration:none}.recommender__output button,.recommender__output input{line-height:normal}.recommender__output input[type=search]{-webkit-appearance:textfield}.recommender__output input[type=search]::-webkit-search-decoration,.recommender__output input[type=search]::-webkit-search-cancel-button{-webkit-appearance:none}.recommender__output button::-moz-focus-inner,.recommender__output input::-moz-focus-inner{border:0;padding:0}.recommender__output textarea{overflow:auto;vertical-align:top}.recommender__output img{display:block;max-width:100%;height:auto}.recommender__output textarea:focus,.recommender__output input:focus{outline:0}.recommender__output input{margin:0;padding:0;appearance:none}.recommender__output button{outline:none;border:none;background:none}.recommender__output a{color:inherit;text-decoration:none}@media print{@page{.recommender__output{margin:1cm}}.recommender__output a{page-break-inside:avoid}.recommender__output blockquote{page-break-inside:avoid}.recommender__output table,.recommender__output pre{page-break-inside:avoid}.recommender__output ul,.recommender__output ol,.recommender__output dl{page-break-before:avoid}}#coreRecommenderOutput{padding:1rem;font-family:inherit;font-size:inherit}.recommender_tabs-links{margin-bottom:1rem;display:flex}.recommender_tabs-link{padding:.7rem;color:#757575;border:1px solid #e0e0e0;border-radius:.2rem;border-bottom:none;cursor:default;cursor:pointer}.recommender_tabs-link.arxiv{font-size:1rem;color:#b75400}.recommender_tabs-link.active{border-bottom:1px solid #b75400}.recommender_tabs-link.arxiv-active{color:#424242}.recommender__output:not(:last-child){margin-bottom:1rem}.recommender__output-link{position:absolute;top:0;left:0;width:100%;height:100%}.recommender__output .box{position:relative;padding:.5rem;display:flex;border:1px solid #e0e0e0;transition:.1s ease-in;cursor:pointer}.recommender__output .box:hover{background-color:#eee}.recommender__output .box .thumbnail{margin-right:1rem;text-align:center;background-color:rgba(0,0,0,0)}.recommender__output .box .thumbnail_image{border:1px solid #b75400;display:block;width:3.75rem;height:4.68rem}.recommender__output .box .thumbnail_link{display:flex;flex-direction:column;margin:0;padding:0}.recommender__output .box .thumbnail_caption{width:100%;font-size:.7rem;background-color:#b75400;color:#fff;display:inline-block;text-align:center}.recommender__output .box .content{flex:1}.recommender__output .box .content .title{margin-bottom:.5rem;color:#b75400;font-weight:600;line-height:1.4}.recommender__output .box .content .authors{display:inline;color:#616161}.recommender__output .box .content .authors_link{text-decoration:underline}.recommender__output .box .content .authors_link:not(:first-child){margin-left:.4rem}.recommender__output .box .content .authors_link:not(:last-child):after{content:","}.recommender__output .box .content .yearPublished{color:#616161}.recommender__output .box .content .yearPublished:before{content:"â€€â€¢â€€";opacity:.38}.recommender__output .box .content .abstract{display:-webkit-box;margin-top:.5rem;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}#coreRecommenderOutput .recommender_tabs-loading{text-align:center}#coreRecommenderOutput .recommender_tabs-loading .text{font-size:1.2rem;margin-bottom:.2rem;color:#bdbdbd}#coreRecommenderOutput .recommender_tabs-loading .circle-loader{display:block;width:15px;height:15px;margin:0 auto;border:2px solid #fff;border-top:2px solid #b75400;border-right:2px solid #b75400;border-bottom:2px solid #b75400;border-radius:50%;animation:spin 1s infinite linear}@keyframes spin{from{transform:rotate(0deg)}to{transform:rotate(359deg)}}#coreRecommenderOutput .footer{display:flex;justify-content:flex-end;margin-top:1rem}', ""]);
                const u = a
            },
            645: e => {
                e.exports = function(e) {
                    var t = [];
                    return t.toString = function() {
                        return this.map((function(t) {
                            var r = "",
                                o = void 0 !== t[5];
                            return t[4] && (r += "@supports (".concat(t[4], ") {")), t[2] && (r += "@media ".concat(t[2], " {")), o && (r += "@layer".concat(t[5].length > 0 ? " ".concat(t[5]) : "", " {")), r += e(t), o && (r += "}"), t[2] && (r += "}"), t[4] && (r += "}"), r
                        })).join("")
                    }, t.i = function(e, r, o, n, i) {
                        "string" == typeof e && (e = [
                            [null, e, void 0]
                        ]);
                        var a = {};
                        if (o)
                            for (var u = 0; u < this.length; u++) {
                                var c = this[u][0];
                                null != c && (a[c] = !0)
                            }
                        for (var s = 0; s < e.length; s++) {
                            var m = [].concat(e[s]);
                            o && a[m[0]] || (void 0 !== i && (void 0 === m[5] || (m[1] = "@layer".concat(m[5].length > 0 ? " ".concat(m[5]) : "", " {").concat(m[1], "}")), m[5] = i), r && (m[2] ? (m[1] = "@media ".concat(m[2], " {").concat(m[1], "}"), m[2] = r) : m[2] = r), n && (m[4] ? (m[1] = "@supports (".concat(m[4], ") {").concat(m[1], "}"), m[4] = n) : m[4] = "".concat(n)), t.push(m))
                        }
                    }, t
                }
            },
            81: e => {
                e.exports = function(e) {
                    return e[1]
                }
            },
            379: e => {
                var t = [];

                function r(e) {
                    for (var r = -1, o = 0; o < t.length; o++)
                        if (t[o].identifier === e) {
                            r = o;
                            break
                        } return r
                }

                function o(e, o) {
                    for (var i = {}, a = [], u = 0; u < e.length; u++) {
                        var c = e[u],
                            s = o.base ? c[0] + o.base : c[0],
                            m = i[s] || 0,
                            d = "".concat(s, " ").concat(m);
                        i[s] = m + 1;
                        var p = r(d),
                            _ = {
                                css: c[1],
                                media: c[2],
                                sourceMap: c[3],
                                supports: c[4],
                                layer: c[5]
                            };
                        if (-1 !== p) t[p].references++, t[p].updater(_);
                        else {
                            var l = n(_, o);
                            o.byIndex = u, t.splice(u, 0, {
                                identifier: d,
                                updater: l,
                                references: 1
                            })
                        }
                        a.push(d)
                    }
                    return a
                }

                function n(e, t) {
                    var r = t.domAPI(t);
                    r.update(e);
                    return function(t) {
                        if (t) {
                            if (t.css === e.css && t.media === e.media && t.sourceMap === e.sourceMap && t.supports === e.supports && t.layer === e.layer) return;
                            r.update(e = t)
                        } else r.remove()
                    }
                }
                e.exports = function(e, n) {
                    var i = o(e = e || [], n = n || {});
                    return function(e) {
                        e = e || [];
                        for (var a = 0; a < i.length; a++) {
                            var u = r(i[a]);
                            t[u].references--
                        }
                        for (var c = o(e, n), s = 0; s < i.length; s++) {
                            var m = r(i[s]);
                            0 === t[m].references && (t[m].updater(), t.splice(m, 1))
                        }
                        i = c
                    }
                }
            },
            569: e => {
                var t = {};
                e.exports = function(e, r) {
                    var o = function(e) {
                        if (void 0 === t[e]) {
                            var r = document.querySelector(e);
                            if (window.HTMLIFrameElement && r instanceof window.HTMLIFrameElement) try {
                                r = r.contentDocument.head
                            } catch (e) {
                                r = null
                            }
                            t[e] = r
                        }
                        return t[e]
                    }(e);
                    if (!o) throw new Error("Couldn't find a style target. This probably means that the value for the 'insert' parameter is invalid.");
                    o.appendChild(r)
                }
            },
            216: e => {
                e.exports = function(e) {
                    var t = document.createElement("style");
                    return e.setAttributes(t, e.attributes), e.insert(t, e.options), t
                }
            },
            565: (e, t, r) => {
                e.exports = function(e) {
                    var t = r.nc;
                    t && e.setAttribute("nonce", t)
                }
            },
            795: e => {
                e.exports = function(e) {
                    var t = e.insertStyleElement(e);
                    return {
                        update: function(r) {
                            ! function(e, t, r) {
                                var o = "";
                                r.supports && (o += "@supports (".concat(r.supports, ") {")), r.media && (o += "@media ".concat(r.media, " {"));
                                var n = void 0 !== r.layer;
                                n && (o += "@layer".concat(r.layer.length > 0 ? " ".concat(r.layer) : "", " {")), o += r.css, n && (o += "}"), r.media && (o += "}"), r.supports && (o += "}");
                                var i = r.sourceMap;
                                i && "undefined" != typeof btoa && (o += "\n/*# sourceMappingURL=data:application/json;base64,".concat(btoa(unescape(encodeURIComponent(JSON.stringify(i)))), " */")), t.styleTagTransform(o, e, t.options)
                            }(t, e, r)
                        },
                        remove: function() {
                            ! function(e) {
                                if (null === e.parentNode) return !1;
                                e.parentNode.removeChild(e)
                            }(t)
                        }
                    }
                }
            },
            589: e => {
                e.exports = function(e, t) {
                    if (t.styleSheet) t.styleSheet.cssText = e;
                    else {
                        for (; t.firstChild;) t.removeChild(t.firstChild);
                        t.appendChild(document.createTextNode(e))
                    }
                }
            }
        },
        t = {};

    function r(o) {
        var n = t[o];
        if (void 0 !== n) return n.exports;
        var i = t[o] = {
            id: o,
            exports: {}
        };
        return e[o](i, i.exports, r), i.exports
    }
    r.n = e => {
        var t = e && e.__esModule ? () => e.default : () => e;
        return r.d(t, {
            a: t
        }), t
    }, r.d = (e, t) => {
        for (var o in t) r.o(t, o) && !r.o(e, o) && Object.defineProperty(e, o, {
            enumerable: !0,
            get: t[o]
        })
    }, r.o = (e, t) => Object.prototype.hasOwnProperty.call(e, t), r.nc = void 0, (() => {
        class e {
            constructor(e) {
                this.location = window.location.href, this.translation = e, this.tabsLoadingMarkup = `\n    <div class='recommender_tabs-loading'>\n       <p class='text'>${this.translation.is_loading_works}</p>\n      <div class='circle-loader'/>\n    </div>`, this.footerLinkMarkup = '\n    <div class=\'footer\'>\n      <a href="https://core.ac.uk" target="_blank">\n        <img alt="CORE logo" src="https://core.ac.uk/images/core-logo-circle.svg"/>\n      </a>\n    </div>', this.initialTabs = `\n    <div class="recommender_tabs-links">\n      <button class="recommender_tabs-link active ${this.location.includes("arxiv")&&"arxiv-active"}" id="core">CORE</button>\n    </div>`
            }
            createTabsButton(e) {
                return e.map((e => `\n      <button class="recommender_tabs-link ${"CORE"===e&&"active"} ${this.location.includes("arxiv")&&"arxiv"}" id="${e.toLowerCase().replaceAll(" ","-")}">${e}</button>`)).join("")
            }
            createErrorMessageMarkup(e) {
                return `<p class='text'>${e}</p>`
            }
            createSingleOutputMarkup(e) {
                const t = ((r = e).links.map((({
                    type: e
                }) => (r[e] = r.links.find((t => t.type === e)).url, e))), r);
                var r;
                const {
                    id: o,
                    abstract: n,
                    authors: i,
                    publishedDate: a,
                    yearPublished: u,
                    title: c,
                    similar: s,
                    thumbnail_m: m
                } = t, d = a ? ((e, t = {}) => {
                    const r = new Intl.DateTimeFormat("en-GB", t);
                    try {
                        return 4 === e.toString().length ? e : r.format(new Date(e))
                    } catch (t) {
                        return e
                    }
                })(a) : u;
                return `\n    <div class="recommender__output">\n      <div class="box">\n        <a class="recommender__output-link" href="${s}">\n          <figure class="thumbnail">\n            <a href="${s}" class="thumbnail_link">\n              <img class="thumbnail_image" src="${m||`https://core.ac.uk/image/${o}/medium`}" alt="Thumbnail"/> \n              <span class="thumbnail_caption">Get PDF</span>\n            </a>\n          </figure>\n          <div class="content">\n            <h2 class="title">\n              <a href="${s}">\n                ${c}\n              </a>\n            </h2>\n            <div class="authors">\n              ${i.map((e=>`<a class="authors_link" href="https://core.ac.uk/search?q=author:${e.name}"> <span>${e.name}</span> </a>`)).join("")}\n            </div>\n            <span class="yearPublished">${d}</span>\n            <p class="abstract">\n              ${n}\n            </p>\n          </div>\n          </a>\n        </div>\n        </div>\n      `
            }
            createRecommenderMarkup(e) {
                return `\n    <div class='recommender_tabs-content'>\n    ${e.map((e=>`\n        <div id="recommeder-tab" data-provider="${e.name}">\n          ${e.results.map((e=>this.createSingleOutputMarkup(e))).join("")}\n        </div>`)).join("")}\n    </div>`
            }
        }
        class t {
            constructor(e, t, r) {
                this.RECOMMENDER_URL = "https://api.core.ac.uk/recommender/plugin", this.userInput = e, this.result = null, this.idRec = t, this.translation = r
            }
            generateErrorMessage(e) {
                let t;
                switch (e) {
                    case 500:
                        t = this.translation.processing_request_unspecified_error;
                        break;
                    case 512:
                        t = this.translation.recommender_unavailable;
                        break;
                    case 406:
                        t = this.translation.not_enough_date_to_generate_recommendations;
                        break;
                    default:
                        t = this.translation.unknown_error
                }
                return t
            }
            async fetchData(e, t, r) {
                const o = {
                    method: r
                };
                o.body = JSON.stringify(t);
                const n = await fetch(e, o),
                    i = await n.json();
                if (n.ok) return i.results;
                return {
                    type: "Error",
                    message: this.generateErrorMessage(n.status),
                    code: n.status
                }
            }
            getProperty(e) {
                let t;
                switch (e) {
                    case "documentAuthors":
                        return t = this.getPropertyContent("DC.creator"), "" == t && (t = this.getPropertyContent("DCTERMS.creator")), "" == t && (t = this.getPropertyContent("eprints.creators_name")), "" == t && (t = this.getPropertyContent("citation_author")), t;
                    case "documentTitle":
                        return t = this.getPropertyContent("DC.title"), "" == t && (t = this.getPropertyContent("DCTERMS.title")), "" == t && (t = this.getPropertyContent("eprints.title")), "" == t && (t = this.getPropertyContent("citation_title")), "" == t && (t = this.getPropertyContent("og:title")), "" == t && (t = this.getPropertyContent("citation_title")), "" == t && (t = this.getPropertyContent("title")), t;
                    case "documentAbstract": {
                        t = this.getPropertyContent("DC.description");
                        const e = this.getPropertyContent("DCTERMS.abstract"),
                            r = this.getPropertyContent("eprints.abstract");
                        return "" !== e && e !== t && (t = t + " " + e), "" !== r && r !== t && (t = t + " " + r), "" === t && (t = this.getPropertyContent("DCTERMS.abstract")), "" === t && (t = this.getPropertyContent("eprints.abstract")), "" === t && (t = this.getPropertyContent("og:description")), "" === t && (t = this.getPropertyContent("description")), t
                    }
                    case "documentUrl":
                        return t = this.getPropertyContent("DC.identifier"), "" == t && (t = this.getPropertyContent("DCTERMS.identifier")), "" == t && (t = this.getPropertyContent("eprints.document_url")), "" == t && (t = this.getPropertyContent("og:url")), "" == t && (t = this.getPropertyContent("citation_pdf_url")), t.startsWith("http") ? t : "";
                    case "documentOAI": {
                        const e = "oai:",
                            t = "eprints.eprintid",
                            n = window.location.hostname;
                        var r = this.getPropertyContent(t);
                        if ("" != r) return e + n + ":" + r;
                        if (null != this.getPropertyContent("DC.identifier")) {
                            var o = this.getPropertyContent("DC.identifier");
                            if (o.startsWith("oai:")) return o
                        }
                        return ""
                    }
                    default: {
                        const r = "DCTERMS.",
                            o = "eprints.";
                        return e = "DC.".concat(e), t = this.getPropertyContent(e), "" == t && (e = r.concat(e), t = this.getPropertyContent(e)), "" == t && (e = o.concat(e), t = this.this.getPropertyContent(e)), t
                    }
                }
            }
            getPropertyContent(e) {
                const t = Array.from(document.getElementsByTagName("meta"));
                switch (e) {
                    case "DC.creator":
                    case "DCTERMS.creator":
                    case "eprints.creators_name":
                    case "citation_author":
                        var r = [];
                        for (let o = 0; o < t.length; o++) t[o].getAttribute("name") == e && r.push(t[o].getAttribute("content"));
                        return r;
                    default:
                        for (let r = 0; r < t.length; r++)
                            if (t[r].getAttribute("name") === e || t[r].getAttribute("property") === e) return t[r].getAttribute("content");
                        return ""
                }
            }
            async getSimilarities() {
                let e, t, r, o;
                this.userInput = {}, e = void 0 === this.userInput.documentOAI ? this.getProperty("documentOAI") : this.userInput.documentOAI, t = void 0 === this.userInput.documentTitle ? this.getProperty("documentTitle") : this.userInput.documentTitle, r = void 0 === this.userInput.documentAuthors ? this.getProperty("documentAuthors") : this.userInput.documentAuthors, o = void 0 === this.userInput.documentAbstract ? this.getProperty("documentAbstract") : this.userInput.documentAbstract;
                const n = {
                    limit: 5,
                    identifier: e,
                    abstract: o,
                    authors: r,
                    title: t,
                    idRecommender: this.idRec
                };
                return await this.fetchData(this.RECOMMENDER_URL, n, "POST")
            }
        }
        const o = (e, t, r, o, n = "block") => {
            const i = document.querySelector(e),
                a = document.querySelectorAll(t),
                u = document.querySelectorAll(r);

            function c() {
                u.forEach((e => {
                    e.style.display = "none"
                })), a.forEach((e => {
                    e.classList.remove(o)
                }))
            }

            function s(e = 0) {
                u[e].style.display = n, a[e].classList.add(o)
            }
            c(), s(), i.addEventListener("click", (e => {
                const r = e.target;
                r && (r.classList.contains(t.replace(/\./, "")) || r.parentNode.classList.contains(t.replace(/\./, ""))) && a.forEach(((e, t) => {
                    r !== e && r.parentNode !== e || (c(), s(t))
                }))
            }))
        };
        var n = r(379),
            i = r.n(n),
            a = r(795),
            u = r.n(a),
            c = r(569),
            s = r.n(c),
            m = r(565),
            d = r.n(m),
            p = r(216),
            _ = r.n(p),
            l = r(589),
            h = r.n(l),
            b = r(772),
            g = {};
        g.styleTagTransform = h(), g.setAttributes = d(), g.insert = s().bind(null, "head"), g.domAPI = u(), g.insertStyleElement = _();
        i()(b.Z, g);
        b.Z && b.Z.locals && b.Z.locals;
        (async () => {
            const r = localStorage.getItem("idRecommender"),
                n = localStorage.getItem("userInput"),
                i = (() => {
                    let e;
                    return e = "de" === document.documentElement.lang ? f : y, e
                })(),
                a = new t(n, r, i),
                u = new e(i),
                c = document.getElementById("coreRecommenderOutput");
            c.insertAdjacentHTML("afterbegin", u.initialTabs), c.insertAdjacentHTML("beforeend", u.tabsLoadingMarkup), await a.getSimilarities().then((e => {
                if (document.querySelector(".recommender_tabs-loading").remove(), "Error" === e.type) return c.insertAdjacentHTML("beforeend", u.createErrorMessageMarkup(e.message));
                const t = e.map((e => e.name));
                document.querySelector(".recommender_tabs-links").innerHTML = u.createTabsButton(t), c.insertAdjacentHTML("beforeend", u.createRecommenderMarkup(e)), c.insertAdjacentHTML("beforeend", u.footerLinkMarkup), o(".recommender_tabs-links", ".recommender_tabs-link", "#recommeder-tab", "active", "block")
            }))
        })()
    })()
})();