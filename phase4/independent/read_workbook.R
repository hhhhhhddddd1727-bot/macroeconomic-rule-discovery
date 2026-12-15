# Narrow base-R reader for a byte-pinned .xlsx (inline headers, numeric cells).
# No transformed panel, external spreadsheet library, or Python output is read.
require_sha <- function(path, expected) {
  stopifnot(file.exists(path))
  if (nzchar(Sys.which("sha256sum"))) {
    x <- system2("sha256sum", shQuote(path), stdout=TRUE)
  } else {
    x <- system2("shasum", c("-a","256",shQuote(path)), stdout=TRUE)
  }
  if (!identical(substr(x[[1]], 1, 64), expected))
    stop("Wrong input vintage or changed file: ", path)
}
read_usmpd <- function(path="data/private/USMPD.xlsx") {
  require_sha(path,"5feac163a18b67d403b65007df31ee17d4e99c5d05d823f828908bb74b265bae")
  read_numeric_sheet <- function(id) {
    file <- sprintf("xl/worksheets/sheet%d.xml",id)
    xml <- paste(readLines(unz(path,file),warn=FALSE),collapse="")
    rows <- strsplit(xml, "<row r=", fixed=TRUE)[[1]][-1]
    head <- strsplit(rows[1], "<c r=", fixed=TRUE)[[1]][-1]
    key <- setNames(sub('^"([A-Z]+)1".*$', '\\1', head),
                    sub('^.*?<t>([^<]+)</t>.*$', '\\1', head,perl=TRUE))
    needed <- intersect(c("Date","date_time","Unscheduled","PC","MP1","MP2","ED2","ED3","ED4"),names(key))
    stopifnot(all(c("Date","date_time","MP1","MP2","ED2","ED3","ED4") %in% needed))
    # Parse by column letters (not position); missing cells can be absent in XML.
    nums <- lapply(key[needed],function(col){
      pattern <- paste0('<c r="',col,'[0-9]+"[^>]*><v>([^<]+)</v>')
      hit <- regexec(pattern,rows[-1],perl=TRUE)
      as.numeric(vapply(regmatches(rows[-1],hit),function(x) x[2],character(1)))
    })
    d <- as.data.frame(nums)
    stopifnot(!anyNA(d$Date), !anyNA(d$date_time), !anyDuplicated(d$Date),
              all(floor(d$date_time)==d$Date), all(diff(d$Date)>0))
    d$time_sec <- round((d$date_time-d$Date)*86400)
    d$Date <- as.Date(d$Date,origin="1899-12-30")
    d
  }
  ans <- setNames(lapply(2:5, read_numeric_sheet),c("STMT","PC","ME","MIN"))
  stopifnot(identical(unname(vapply(ans,nrow,integer(1))),c(281L,97L,281L,208L)))
  ans
}
