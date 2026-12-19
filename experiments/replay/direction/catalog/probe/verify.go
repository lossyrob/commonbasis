// Apply the two Kubernetes schema operations to selected rendered spec fields.
// This is a pure data test. It never constructs a client.
package main

import (
    "encoding/json"
    "fmt"
    "os"
    ext "k8s.io/apiextensions-apiserver/pkg/apis/apiextensions"
    v1 "k8s.io/apiextensions-apiserver/pkg/apis/apiextensions/v1"
    schema "k8s.io/apiextensions-apiserver/pkg/apiserver/schema"
    defaults "k8s.io/apiextensions-apiserver/pkg/apiserver/schema/defaulting"
)

type Case struct {
    Version string
    Label string
    Kind string
    Field string
    Input map[string]interface{}
    Definition v1.JSONSchemaProps
}
func must(err error) {
    if err != nil { panic(err) }
}
func main() {
    var entries []Case
    d,err:=os.ReadFile("/probe/inputs.json")
    must(err)
    must(json.Unmarshal(d,&entries))
    for _, e := range entries {
        var props ext.JSONSchemaProps
        must(v1.Convert_v1_JSONSchemaProps_To_apiextensions_JSONSchemaProps(&e.Definition,&props,nil))
        typed,err:=schema.NewStructural(&props)
        must(err)
        val,seen:=e.Input[e.Field]
        before:=fmt.Sprintf("%t/%T",seen,val)
        defaults.PruneNonNullableNullsWithoutDefaults(e.Input,typed)
        defaults.Default(e.Input,typed)
        updated,ok:=e.Input[e.Field]
        after:=fmt.Sprintf("%t/%T",ok,updated)
        if field,ok:=updated.(string);ok {after+="/"+field}
        fmt.Printf("%s|%s|%s|%s|%s|%s\n",e.Version,e.Label,e.Kind,e.Field,before,after)
    }
}
