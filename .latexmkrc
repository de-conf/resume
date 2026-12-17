$pdf_mode = 5;  # use xelatex
$xdvipdfmx = 'python3 md5-hashquine/build.py %D %O %S' if grep { m{(?:^|/)resume-zh(?:\.tex)?$} } @ARGV;
$pdflatex = 'xelatex %O %S';  # fallback if invoked with -pdf
$ENV{TEXINPUTS} = ".:fontawesome5:" . ($ENV{TEXINPUTS} // "");
