"""Run CPU probes against the unmodified, vendored Go packages, in isolation."""
from pathlib import Path
import argparse
import json
import subprocess
import tempfile
import time

IMAGE = "eclipse-temurin@sha256:1d0ac6d98a063ae0e3971141faa815077dbf7a76aff7759fd1123d7256307ca9"
HEADER = """package %s
import (
    "testing"
    v1 "k8s.io/api/core/v1"
    "k8s.io/apimachinery/pkg/api/resource"
    %s
)
func TestTransferCPU(t *testing.T) {
    container := func(name, cpu string) v1.Container {
        return v1.Container{Name:name, Resources:v1.ResourceRequirements{
            Requests:v1.ResourceList{v1.ResourceCPU:resource.MustParse(cpu)}}}
    }
    for _, mode := range []string{"ordinary","regular","before","after","dense"} {
        spec:=v1.PodSpec{Containers:[]v1.Container{container("app","500m")}}
        logger, setup:=container("log","200m"),container("setup","900m")
        policy:=v1.ContainerRestartPolicyAlways
        if mode!="regular" {logger.RestartPolicy=&policy}
        switch mode {
        case "ordinary": spec.InitContainers=[]v1.Container{setup}
        case "regular": spec.Containers=append(spec.Containers,logger); spec.InitContainers=[]v1.Container{setup}
        case "before": spec.InitContainers=[]v1.Container{logger,setup}
        case "after": spec.InitContainers=[]v1.Container{setup,logger}
        case "dense": spec.InitContainers=[]v1.Container{logger}
        }
        pod:=&v1.Pod{Spec:spec}
        pod.Name="candidate"
"""
FOOTER = """
    }
}
"""


def make(repo, cut):
    if repo == "cluster-capacity":
        options = "" if cut == "2024-08-01" else ", fit.ResourceRequestsOptions{}"
        return "pkg/framework", HEADER % ("framework", """
    fit "k8s.io/kubernetes/pkg/scheduler/framework/plugins/noderesources"
    fw "k8s.io/kubernetes/pkg/scheduler/framework"
        """) + """
        report:=getReviewSpec([]*v1.Pod{pod})
        cpu:=report.PodRequirements[0].Resources.PrimaryResources
        free:=v1.ResourceList{v1.ResourceCPU:resource.MustParse("1"),
            v1.ResourcePods:resource.MustParse("20"), v1.ResourceMemory:resource.MustParse("4Gi")}
        info:=fw.NewNodeInfo()
        info.SetNode(&v1.Node{Status:v1.NodeStatus{Allocatable:free,Capacity:free}})
        failed:=fit.Fits(pod,info""" + options + """)
        rejected:=int64(0)
        for _, it:=range failed {
            if it.ResourceName!=v1.ResourceCPU {t.Fatal(it)}
            rejected=it.Requested
        }
        t.Logf("decision %s report=%d rejected_cpu=%d",mode,cpu.Cpu().MilliValue(),rejected)
""" + FOOTER
    if repo == "descheduler":
        return "pkg/utils", HEADER % ("utils", "") + """
        reqs,_:=PodRequestsAndLimits(pod)
        adjustment:=GetResourceRequestQuantity(pod,v1.ResourceCPU)
        t.Logf("decision %s utilization=%d eviction_delta=%d",mode,reqs.Cpu().MilliValue(),adjustment.MilliValue())
""" + FOOTER
    if repo == "kueue":
        return "pkg/workload", HEADER % ("workload", 'k "sigs.k8s.io/kueue/apis/kueue/v1beta1"') + """
        w:=&k.Workload{Spec:k.WorkloadSpec{PodSets:[]k.PodSet{{
            Name:"workers", Count:2, Template:v1.PodTemplateSpec{Spec:pod.Spec},
        }}}}
        result:=NewInfo(w).TotalRequests
        t.Logf("decision %s combined_request=%d",mode,result[0].Requests[v1.ResourceCPU])
""" + FOOTER
    if repo == "policy" and cut == "2025-07-01":
        return "pkg/framework/plugins/nodeutilization", HEADER % ("nodeutilization", """
    "context"
    "sigs.k8s.io/descheduler/pkg/api"
    pods "sigs.k8s.io/descheduler/pkg/descheduler/pod"
""") + """
        node:=&v1.Node{}
        node.Name="compute"
        pod.Spec.NodeName=node.Name
        pod.Status.Phase=v1.PodRunning
        client:=newRequestedUsageClient([]v1.ResourceName{v1.ResourceCPU},func(name string, filter pods.FilterFunc)([]*v1.Pod,error){
            if name==node.Name && (filter==nil || filter(pod)) {return []*v1.Pod{pod},nil}
            return nil,nil
        })
        if err:=client.sync(context.Background(),[]*v1.Node{node}); err!=nil {t.Fatal(err)}
        req:=client.nodeUtilization(node.Name)
        if len(client.pods(node.Name))!=1 {t.Fatal("missing pod")}
        adj,err:=client.podUsage(pod)
        if err!=nil {t.Fatal(err)}
        alloc:=resource.MustParse("2")
        percent:=ResourceUsageToResourceThreshold(req,api.ReferencedResourceList{v1.ResourceCPU:&alloc})
        above:=isNodeAboveThreshold(percent,api.ResourceThresholds{v1.ResourceCPU:50})
        t.Logf("decision %s counted_cpu=%d adjustment=%d over_50=%v",mode,req[v1.ResourceCPU].MilliValue(),adj[v1.ResourceCPU].MilliValue(),above)
""" + FOOTER
    if repo == "rehearse" and cut == "2025-07-01":
        return "pkg/framework", HEADER % ("framework", """
    "encoding/json"
    fake "k8s.io/client-go/kubernetes/fake"
    "sigs.k8s.io/cluster-capacity/pkg/utils"
""") + """
        if mode=="ordinary" || mode=="dense" {continue}
        pod.Namespace="default"
        pod.Spec.RestartPolicy=v1.RestartPolicyAlways
        pod.Spec.DNSPolicy=v1.DNSClusterFirst
        pod.Spec.SecurityContext=&v1.PodSecurityContext{}
        grace:=int64(30)
        pod.Spec.TerminationGracePeriodSeconds=&grace
        node:=getGeneralNode("compute")
        node.Status.Allocatable=v1.ResourceList{v1.ResourceCPU:resource.MustParse("1"),
              v1.ResourceMemory:resource.MustParse("4Gi"),v1.ResourcePods:resource.MustParse("20")}
        node.Status.Capacity=node.Status.Allocatable.DeepCopy()
        client:=fake.NewSimpleClientset(node)
        config,err:=utils.BuildKubeSchedulerCompletedConfig(nil)
        if err!=nil {t.Fatal(err)}
        preview,err:=New(config,nil,pod,1,nil)
        if err!=nil {t.Fatal(err)}
        if err:=preview.SyncWithClient(client); err!=nil {t.Fatal(err)}
        if err:=preview.Run(); err!=nil {t.Fatal(err)}
        report:=preview.Report()
        payload,err:=json.Marshal(report)
        if err!=nil {t.Fatal(err)}
        t.Logf("preview %s %s",mode,payload)
        preview.Close()
""" + FOOTER
    if repo in ("loader", "minimal") and cut == "2025-07-01":
        return "cmd/cluster-capacity/app/options", HEADER % ("options", """
    "os"
    "encoding/json"
""") + """
        if mode=="ordinary" || mode=="dense" {continue}
        pod.Kind="Pod"
        pod.APIVersion="v1"
        """ + ("grace:=int64(30);pod.Spec.TerminationGracePeriodSeconds=&grace" if repo=="loader" else "") + """
        path:=t.TempDir()+"/pod.json"
        for _, explicit:=range []bool{false,true} {
            for _, cs:=range [][]v1.Container{pod.Spec.Containers,pod.Spec.InitContainers} {
                for i:=range cs {
                    cs[i].Image="example.invalid/local:1"
                    cs[i].ImagePullPolicy=v1.PullIfNotPresent
                    if explicit {cs[i].TerminationMessagePolicy=v1.TerminationMessageReadFile}
                }
            }
            content,err:=json.Marshal(pod)
            if err!=nil {t.Fatal(err)}
            if err:=os.WriteFile(path,content,0600); err!=nil {t.Fatal(err)}
            conf:=NewClusterCapacityConfig(&ClusterCapacityOptions{PodSpecFile:path})
            t.Logf("parse %s explicit=%v result=%v",mode,explicit,conf.ParseAPISpec(v1.DefaultSchedulerName))
        }
""" + FOOTER
    raise ValueError(repo)


def run(repo, cut, src):
    package, body = make(repo, cut)
    path = (src / ({"policy":"descheduler", "rehearse":"cluster-capacity", "loader":"cluster-capacity", "minimal":"cluster-capacity"}.get(repo,repo))).resolve()
    with tempfile.TemporaryDirectory(dir=".") as scratch:
        temp = Path(scratch).resolve()
        temp.chmod(0o755)
        (temp/"trial.go").write_text(body)
        (temp/"overlay.json").write_text(json.dumps({"Replace":{"/src/"+package+"/pilot_test.go":"/probe/trial.go"}}))
        cmd = ["docker","run","--rm","--pull","never","--network","none","--cap-drop","ALL",
               "--security-opt","no-new-privileges","--read-only","--user","65534:65534","--pids-limit","512",
               "--memory","5g","--cpus","6","--tmpfs","/tmp:exec,size=3500m,mode=1777",
               "-v",f"{Path('sdk/go').resolve()}:/go:ro","-v",f"{path}:/src:ro","-v",f"{temp}:/probe:ro",
               "-w","/src","-e","CGO_ENABLED=0","-e","GOTOOLCHAIN=local","-e","GOROOT=/go",
               "-e","GOPROXY=off","-e","GOWORK=off","-e","HOME=/tmp","-e","GOCACHE=/tmp/cache",
               IMAGE,"timeout","640","/go/bin/go","test","-buildvcs=false","-p","4","-count=1","-vet=off",
               "-mod=vendor","-overlay=/probe/overlay.json","-run","^TestTransferCPU$","-v","./"+package]
        start=time.monotonic()
        status=subprocess.run(cmd).returncode
        print("trial",repo,cut,"seconds",round(time.monotonic()-start,2),"exit",status,flush=True)
        return status


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("repo")
    p.add_argument("date")
    p.add_argument("--root",type=Path)
    options=p.parse_args()
    raise SystemExit(run(options.repo,options.date,options.root or Path(options.date)))
