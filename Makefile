DEPS:= resume.cls page-style.tex resume.jpg fontawesome5.sty .latexmkrc md5-hashquine/build.py md5-hashquine/optimized.pdf md5-hashquine/optimized.sha256
TEMPLATE:= resume-zh.tex resume.cls page-style.tex resume.jpg
SRCS:= resume-zh.tex
PDFS:= $(SRCS:%.tex=%.pdf)

DATE= $(shell date +%Y%m%d)
DISTDIR= resume.$(DATE)

# Environment variables
TEXINPUTS:= .:fontawesome5:$(TEXINPUTS)

all: zh
template: $(TEMPLATE)
	mkdir -p dist/template
	cp $(TEMPLATE) dist/template/
	cd dist/template && latexmk -norc -silent -halt-on-error -xelatex resume-zh.tex
	zip -q - $(TEMPLATE) > dist/resume-template.zip

zh: resume-zh.pdf
	@python3 md5-hashquine/build.py --check $< || $(MAKE) -B $< -o md5-hashquine/.cache/.ready

resume-zh.pdf: resume-zh.tex $(DEPS) | md5-hashquine/.cache/.ready
	env TEXINPUTS=$(TEXINPUTS) latexmk -silent -g -halt-on-error -xelatex $<

md5-hashquine/.cache/.ready: Makefile
	python3 -m pip install --upgrade --target md5-hashquine/.cache pypdf==7.4.0 fonttools==4.69.1
	touch $@

dist: all
	mkdir $(DISTDIR)
	cp --parents Makefile $(DEPS) md5-hashquine/LICENSE $(SRCS) $(PDFS) $(DISTDIR)/
	tar -cjf $(DISTDIR).tar.bz2 $(DISTDIR)/
	rm -r $(DISTDIR)

clean:
	for f in $(SRCS); do \
		latexmk -c $$f; \
	done
	touch $(SRCS)

cleanall:
	for f in $(SRCS); do \
		latexmk -C $$f; \
	done

.PHONY: all zh template dist clean cleanall
