// FAQ on the shadcn Accordion. Panels stay mounted (hidden until opened) so every answer
// is in the prerendered HTML for search engines and find-in-page.
import { Accordion, AccordionContent, AccordionItem, AccordionTrigger } from "@/components/ui/accordion";

export type QA = { q: string; a: string };

export default function Faq({ items }: { items: QA[] }) {
  return (
    <Accordion className="border-t">
      {items.map((it) => (
        <AccordionItem key={it.q} value={it.q} className="border-b">
          <AccordionTrigger className="py-5 font-mono text-[16px] font-medium tracking-[-0.015em] hover:no-underline sm:text-[17px]">
            {it.q}
          </AccordionTrigger>
          <AccordionContent keepMounted hiddenUntilFound className="max-w-[68ch] pb-6 text-[15px] leading-relaxed text-muted-foreground [&_code]:rounded-md [&_code]:bg-muted [&_code]:px-1.5 [&_code]:py-0.5 [&_code]:text-[0.86em] [&_code]:text-foreground">
            <p dangerouslySetInnerHTML={{ __html: it.a }} />
          </AccordionContent>
        </AccordionItem>
      ))}
    </Accordion>
  );
}
