# Gera o lxqt-panel.qss de uma variante: troca cada trecho entre
# "/* [nome] */" e "/* [/nome] */" do QSS principal pelo trecho de mesmo nome
# do arquivo da variante.
# Uso: awk -f apply-variant.awk variante.qss lxqt-panel.qss > saida.qss
function marca(linha,   m) {
    if (match(linha, /^\/\* \[\/?[a-z0-9-]+\] \*\/$/)) {
        m = linha
        sub(/^\/\* \[/, "", m); sub(/\] \*\/$/, "", m)
        return m
    }
    return ""
}
FNR == NR {                      # 1º arquivo: a variante
    m = marca($0)
    if (m != "" && substr(m, 1, 1) != "/") { nome = m; trecho[nome] = ""; next }
    if (m != "") { nome = ""; next }
    if (nome != "") trecho[nome] = trecho[nome] $0 "\n"
    next
}
{                                # 2º arquivo: o QSS principal
    m = marca($0)
    if (m != "" && substr(m, 1, 1) != "/") {
        if (!(m in trecho)) { print "trecho sem substituto: " m > "/dev/stderr"; erro = 1 }
        printf "%s", trecho[m]; pula = 1; usados[m] = 1; next
    }
    if (m != "") { pula = 0; next }
    if (!pula) print
}
END {
    for (n in trecho) if (!(n in usados)) { print "trecho não encontrado no QSS: " n > "/dev/stderr"; erro = 1 }
    exit erro
}
